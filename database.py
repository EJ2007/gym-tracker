import sqlite3
import math
from pathlib import Path
from datetime import timezone


DB_PATH = Path(__file__).with_name("workouts.db")
WEIGHT_UNIT_PREFERENCE_KEY = "preferred_weight_unit"
VALID_WEIGHT_UNITS = {"kg", "lb"}


def _connect(db_path: Path | None) -> sqlite3.Connection:
    # Streamlit and local scripts use the current default DB_PATH. Demo callers will give their path.
    if db_path is None:
        db_path = DB_PATH

    return sqlite3.connect(db_path)


def initialize_database(*, db_path: Path | None = None):
    connection = _connect(db_path)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS workout_plans (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS plan_exercises (
                    id INTEGER PRIMARY KEY,
                    plan_id INTEGER NOT NULL,
                    position INTEGER NOT NULL,
                    exercise TEXT NOT NULL,
                    sets INTEGER NOT NULL,
                    reps INTEGER NOT NULL,
                    weight REAL NOT NULL,
                    FOREIGN KEY (plan_id)
                        REFERENCES workout_plans(id)
                        ON DELETE CASCADE
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS completed_workouts (
                    id INTEGER PRIMARY KEY,
                    session_key TEXT NOT NULL UNIQUE,
                    plan_name TEXT NOT NULL,
                    started_at TEXT NOT NULL,
                    finished_at TEXT NOT NULL,
                    duration_seconds REAL NOT NULL CHECK (duration_seconds >= 0),
                    weight_unit TEXT NOT NULL DEFAULT 'kg'
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS completed_sets (
                    id INTEGER PRIMARY KEY,
                    workout_id INTEGER NOT NULL,
                    position INTEGER NOT NULL,
                    exercise TEXT NOT NULL,
                    set_number INTEGER NOT NULL CHECK (set_number >= 1),
                    reps INTEGER NOT NULL CHECK (reps >= 0),
                    weight REAL NOT NULL CHECK (weight >= 0),
                    FOREIGN KEY (workout_id)
                        REFERENCES completed_workouts(id) ON DELETE CASCADE
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS app_metadata (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
            """)

            # Check the migration flag to avoid converting old weights to kg twice.
            migrated = connection.execute(
                "SELECT value FROM app_metadata WHERE key = 'weights_migrated_to_kg'"
            ).fetchone()

            if migrated is None:
                connection.execute(
                    "UPDATE plan_exercises SET weight = weight / 2.20462"
                )
                connection.execute(
                    "UPDATE completed_sets SET weight = weight / 2.20462"
                )
                connection.execute(
                    "UPDATE completed_workouts SET weight_unit = 'kg'"
                )
                connection.execute(
                    """
                    INSERT INTO app_metadata (key, value)
                    VALUES ('weights_migrated_to_kg', 'true')
                    """
                )
    finally:
        connection.close()


def save_workout_plan(plan_name, exercises, *, db_path: Path | None = None):
    connection = _connect(db_path)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        # Roll back the whole plan if any exercise fails to save.
        with connection:
            cursor = connection.execute(
                "INSERT INTO workout_plans (name) VALUES (?)",
                (plan_name,),
            )

            plan_id = cursor.lastrowid

            # Store each position so the library can restore the user's exercise order.
            for position, exercise in enumerate(exercises):
                connection.execute(
                    """
                    INSERT INTO plan_exercises
                        (plan_id, position, exercise, sets, reps, weight)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        plan_id,
                        position,
                        exercise["Exercise"],
                        exercise["Sets"],
                        exercise["Reps"],
                        exercise["Weight"],
                    ),
                )

        return plan_id
    finally:
        connection.close()


def load_preferred_weight_unit(*, db_path: Path | None = None):
    connection = _connect(db_path)

    try:
        row = connection.execute(
            "SELECT value FROM app_metadata WHERE key = ?",
            (WEIGHT_UNIT_PREFERENCE_KEY,),
        ).fetchone()
        if row is None or row[0] not in VALID_WEIGHT_UNITS:
            return "kg"
        return row[0]
    finally:
        connection.close()


def save_preferred_weight_unit(unit, *, db_path: Path | None = None):
    if unit not in VALID_WEIGHT_UNITS:
        raise ValueError("Weight unit must be kg or lb.")

    connection = _connect(db_path)

    try:
        # Changing the display unit leaves all stored weights in kilograms.
        with connection:
            connection.execute(
                """
                INSERT INTO app_metadata (key, value)
                VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                (WEIGHT_UNIT_PREFERENCE_KEY, unit),
            )
    finally:
        connection.close()
        

def save_completed_workout(workout, sets, finished_at, *, db_path: Path | None = None):
    # Only checked sets need valid entries because only those sets go into history.
    completed_sets = [row for row in sets if row.get("Completed")]
    if not completed_sets:
        raise ValueError("Mark at least one set as Completed before finishing.")

    for row in completed_sets:
        if not (row.get("Exercise") or "").strip():
            raise ValueError("Each completed set needs an exercise name.")
        # Weights can be fractional, but set numbers and reps must be whole numbers.
        for field, minimum in (("Set", 1), ("Reps", 0), ("Weight", 0)):
            value = row.get(field)
            if (
                not isinstance(value, (int, float))
                or not math.isfinite(value)
                or value < minimum
                or (field != "Weight" and value != int(value))
            ):
                raise ValueError(f"Enter a valid {field.lower()} for each completed set.")

    duration = max(0, (finished_at - workout["started_at"]).total_seconds())
    connection = _connect(db_path)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        with connection:
            # Retrying the same workout must not create a second history entry.
            cursor = connection.execute(
                """
                INSERT INTO completed_workouts
                    (session_key, plan_name, started_at, finished_at, duration_seconds, weight_unit)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(session_key) DO NOTHING
                """,
                (workout["session_key"], workout["Plan Name"],
                 workout["started_at"].isoformat(), finished_at.isoformat(), duration, "kg"),
            )
            if cursor.rowcount == 0:
                # Return the original ID before the loop can insert the same sets again.
                return connection.execute(
                    "SELECT id FROM completed_workouts WHERE session_key = ?",
                    (workout["session_key"],),
                ).fetchone()[0]

            workout_id = cursor.lastrowid
            for position, row in enumerate(completed_sets):
                connection.execute(
                    """
                    INSERT INTO completed_sets
                        (workout_id, position, exercise, set_number, reps, weight)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (workout_id, position, row["Exercise"].strip(),
                     row["Set"], row["Reps"], row["Weight"]),
                )
        return workout_id
    finally:
        connection.close()


def load_weekly_progress(week_start, week_end, *, db_path: Path | None = None):
    """Return totals for workouts started at [week_start, week_end).

    Pass timezone-aware datetimes. The database must already be initialized.
    Volume is returned in kg and duration in seconds, ready for UI conversion.
    """
    # A timezone is required so midnight refers to an unambiguous instant.
    if week_start.utcoffset() is None or week_end.utcoffset() is None:
        raise ValueError("Week boundaries must include a timezone.")
    if week_end <= week_start:
        raise ValueError("Week end must be after week start.")

    # Normalize inputs to UTC, the timezone used by the workout logger.
    boundaries = (
        week_start.astimezone(timezone.utc).isoformat(),
        week_end.astimezone(timezone.utc).isoformat(),
    )
    connection = _connect(db_path)
    connection.row_factory = sqlite3.Row

    try:
        # WITH defines a temporary query result, not a new database table.
        # julianday compares timestamps as instants, including their UTC offsets.
        # >= includes this Monday; < excludes the next Monday.
        row = connection.execute(
            """
            WITH weekly_workouts AS (
                SELECT id, duration_seconds
                FROM completed_workouts
                WHERE julianday(started_at) >= julianday(?)
                  AND julianday(started_at) < julianday(?)
            )
            SELECT
                COUNT(*) AS workouts,
                COALESCE(SUM(duration_seconds), 0) AS duration_seconds,
                (
                    SELECT COALESCE(SUM(s.reps * s.weight), 0)
                    FROM completed_sets AS s
                    JOIN weekly_workouts AS w ON s.workout_id = w.id
                ) AS volume_kg
            FROM weekly_workouts
            """,
            boundaries,
        ).fetchone()

        # Duration is summed separately from sets to count each workout once.
        # COALESCE above replaces empty SUM results with zero.
        return {
            "workouts": row["workouts"],
            "volume_kg": float(row["volume_kg"]),
            "duration_seconds": float(row["duration_seconds"]),
        }
    finally:
        connection.close()


def load_workout_plans(*, db_path: Path | None = None):
    connection = _connect(db_path)
    connection.row_factory = sqlite3.Row

    try:
        plans = connection.execute(
            "SELECT id, name FROM workout_plans ORDER BY id"
        ).fetchall()

        saved_plans = []
        for plan in plans:
            exercises = connection.execute(
                """
                SELECT exercise, sets, reps, weight
                FROM plan_exercises
                WHERE plan_id = ?
                ORDER BY position, id
                """,
                (plan["id"],),
            ).fetchall()

            saved_plans.append(
                {
                    "id": plan["id"],
                    "Plan Name": plan["name"],
                    "Exercises": [
                        {
                            "Exercise": exercise["exercise"],
                            "Sets": exercise["sets"],
                            "Reps": exercise["reps"],
                            "Weight": exercise["weight"],
                        }
                        for exercise in exercises
                    ],
                }
            )

        return saved_plans
    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
