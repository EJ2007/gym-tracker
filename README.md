# Gym Tracker

Build workout plans, log completed sets, and track weekly volume and duration.
Use the [local Streamlit app](#local-streamlit-setup) to record real workouts.
The [Next.js preview](frontend/README.md) lets you explore a sample workout
without touching your data.

## Architecture

| Component | How it works today |
| --- | --- |
| [Streamlit app](app.py) | Python pages call the data layer directly to save plans, preferences, and completed workouts in SQLite. |
| [Next.js dashboard](frontend/README.md) | View weekly totals and create routines with ordered exercise targets. History and the Push Day workout preview still use [sample data](frontend/app/sample.ts). |
| [FastAPI service](api/README.md) | `GET /api/progress/weekly` and `GET` or `POST /api/plans` use the visitor's temporary database. `GET /api/health` checks availability without opening SQLite. |

Run FastAPI and Next.js in separate terminals for the local web demo.
The local Streamlit app runs without either service.

For example, [Home](home.py) asks [week_helpers.py](week_helpers.py) for the
Toronto week in UTC, passes those boundaries to
[`load_weekly_progress()`](database.py), and displays the totals. Keeping
these calculations outside the page makes them reusable from Python API routes.

## Streamlit Screenshots

### Weekly Progress

![Home dashboard showing weekly workout totals and a seven-day calendar](docs/images/home.png)

### Start a Workout

![Saved plan selection with an exercise preview, weight unit selector, and Start workout button](docs/images/start-workout.png)

## Streamlit Features

- **Home:** weekly workout count, training volume, total duration, and a
  Monday-to-Sunday calendar.
- **Workout Library:** create named plans with exercise suggestions, sets, reps,
  and weights; save plans to SQLite; close/resume or discard an unfinished plan.
- **Start New Workout:** select a saved plan, edit individual sets in tables
  grouped by exercise, add/delete exercises and sets, and mark sets completed.
- **Finish workout:** save completed sets and elapsed workout duration without
  changing the original library plan.
- **My Page:** choose kg or lb as the preferred input/display unit.

## Local Streamlit Setup

The project has been developed with Python 3.12. Streamlit is the dependency
listed in `requirements.txt`; SQLite support is included with Python.

Run these commands in a terminal, starting in the project folder.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If `.venv` already exists, skip the first command.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install tzdata
.\.venv\Scripts\python.exe -m streamlit run app.py
```

`tzdata` supplies timezone information on systems without an IANA timezone
database, including typical Windows installations.

Open the local URL printed by Streamlit, usually `http://localhost:8501`.
Keep the terminal running while using the app. Press `Ctrl+C` to stop it.
Run `app.py` as the entry point, rather than running the individual page files.

The app automatically creates `workouts.db` and its tables. No separate database
server or manual creation of the database file is needed.

## Testing

Run these commands from the project folder with the virtual environment active.
If you followed the Windows PowerShell setup above, replace `python` with
`.\.venv\Scripts\python.exe` in each command. The tests run without starting
Streamlit or opening the workout database.

Install the app dependencies and both test frameworks together.

```bash
python -m pip install -r requirements-dev.txt
```

Run the full **pytest** suite. The API tests run in process, so no server
needs to be running.

```bash
python -m pytest -q
```

| Tests | What they verify |
| --- | --- |
| [Units](tests/unit/test_units.py) | kg/lb conversions, round trips, weight increments, and labels |
| [Exercise display](tests/unit/test_display_helpers.py) | Converted weights preserve exercise order and leave the original weights unchanged |
| [Week boundaries](tests/unit/test_week_helpers.py) | Monday and Sunday dates, UTC conversion, and the 167-hour Toronto week when daylight saving starts |
| [API health](tests/test_health.py) | The health endpoint returns the expected status and JSON without connecting to SQLite |
| [Storage isolation](tests/test_demo_storage.py) | Two temporary SQLite databases keep plans and preferred units separate |
| [Demo sessions](tests/test_demo_sessions.py) | One sample plan per session, empty weekly totals, cookie handling, expiry and cleanup |

To run one group, pass its file path, for example
`python -m pytest -q tests/unit/test_week_helpers.py`. The
[`isolated_sqlite` fixture](tests/conftest.py) protects the session tests and
the `demo_db` fixture by blocking SQLite connections outside the test directory.

Run the **Robot Framework** tests. They use the Python functions in `units.py`
as keywords to check that 10 kg converts to 22.0462 lb and back.

```bash
python -m robot --outputdir reports tests/robot
```

Open `reports/report.html` in a browser for the pass/fail summary. If a test
fails, open `reports/log.html` to inspect each keyword and its arguments.
`reports/output.xml` contains the same run's results for automated tools.
Git ignores the `reports/` folder, and each run replaces these files.

For the Next.js preview, see the [frontend checks](frontend/README.md#check-the-production-build)
for TypeScript validation, a production build, and a manual workout walkthrough.

## Workout Workflow

1. Open **My Page** and choose your preferred weight unit.
2. In **Workout Library**, click **Create new workout plan** and name the plan.
3. Add exercises, sets, reps, and weights, then click **Save workout plan**.
4. Open **Start New Workout**, select the plan, and click **Start workout**.
5. Adjust your sets and check **Completed** as you finish them.
6. Click **Apply changes** before switching pages or changing display units.
7. Click **Finish workout** to record the results. This also submits the latest
   table edits; a separate Apply changes click is not required first.
8. Open **Home** to see updated weekly totals.

At least one set must be marked Completed to finish. Only checked sets are
recorded. Duration is elapsed time from Start workout to Finish workout,
including breaks; there is no pause timer.

## Weekly Progress

Each week starts at midnight on Monday in `America/Toronto`. Once you finish
a workout, its full duration and volume count toward the week it started.
A workout that starts on Sunday and ends on Monday counts toward Sunday's
week. A workout that starts exactly at midnight on Monday counts toward the
new week. The app converts both week boundaries to UTC for the database
query, accounting for daylight saving time.

| Metric | Calculation |
| --- | --- |
| Workouts | Count of completed workouts that started during the week |
| Volume | Sum of `reps * weight` across their completed sets |
| Duration | Sum of workout durations in seconds, divided by 3,600 |

Each stored set is one row, so volume is not multiplied by the number of sets
again. Weights are stored in kg and converted for display when lb is selected.
Weeks with no completed workouts show zero totals.

## Local App Files

| File | Purpose |
| --- | --- |
| `app.py` | App configuration, shared header, and page navigation |
| `home.py` | Weekly totals and calendar |
| `workout_library.py` | Plan builder and saved plan display |
| `start_new_workout.py` | Active workout editing and completion |
| `mypage.py` | Persisted weight-unit preference |
| `database.py` | SQLite initialization, saving, loading, and weekly queries |
| `exercises.py` | Exercise suggestions |
| `units.py` | kg/lb conversions, weight labels, and input increments |
| `display_helpers.py` | Exercise copies with weights converted for display |
| `week_helpers.py` | Toronto calendar dates and UTC query boundaries |
| `check_database.py` | Script for inspecting saved plans |
| `requirements.txt` | App dependencies |
| `requirements-api.txt` | FastAPI and Uvicorn |
| `requirements-dev.txt` | App, API, and test dependencies |
| `workouts.db` | Local database, created automatically and ignored by Git |

## Data Storage

SQLite stores data in `workouts.db` beside `database.py`:

- `workout_plans` and `plan_exercises`: saved library plans.
- `completed_workouts` and `completed_sets`: finished workout history.
- `app_metadata`: preferences and migration markers.

The initializer includes a one-time migration of legacy pound-based weights to
kg. Do not remove the migration marker from an existing database.

Unfinished plans and active workouts use Streamlit session state. Apply changes
keeps edits in that session; it does not save an unfinished workout to SQLite.
A browser reload, disconnected session, or server restart can lose this work.
Saved plans and finished workouts remain in the database.

The database is excluded from Git, so pushing code to GitHub does **not** back up
workout data. To back it up locally, stop the app and copy `workouts.db` to a safe
location. Keep credentials and `.streamlit/secrets.toml` out of version control.

## Current Scope

The Streamlit app is local and single-user. There are no accounts or per-user data
separation. The calendar displays the current week's dates; it is not yet a
workout scheduling or daily-history interface. Detailed history browsing,
progress charts, and recovery of unfinished workouts are potential next steps.

## Troubleshooting

- **An import fails after adding a database function:** stop and restart
  Streamlit so Python reloads the module. Confirm the editor saved the file.
- **`No module named database`:** run from the project folder and keep the
  project files together. Do not install a package named `database`.
- **`ZoneInfoNotFoundError`:** install `tzdata` in the active Python environment.
- **The app URL stops working:** the local Streamlit server must remain running.
- **Weekly totals are zero:** check that you started the workout during the
  current week in Toronto, marked at least one set as completed, and clicked
  **Finish workout**.
