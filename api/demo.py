"""Temporary workout data for the single-process local demo."""

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from secrets import token_urlsafe
from tempfile import TemporaryDirectory
from threading import Lock
from time import monotonic

import database
from week_helpers import get_week_boundaries_utc


SESSION_SECONDS = 60 * 60
MAX_SESSIONS = 32


class DemoFullError(Exception):
    """All temporary stores are in use."""


class DemoSession:
    """One visitor's temporary database, seeded only when the session starts."""

    def __init__(self):
        self.directory = TemporaryDirectory(prefix="gym-demo-")
        self.db_path = Path(self.directory.name) / "demo.db"
        self.expires_at = monotonic() + SESSION_SECONDS
        self.active_requests = 0

        # Give each bench set its own target because their reps and weights differ.
        exercises = [
            {"Exercise": "Bench press", "Sets": 1, "Reps": 10, "Weight": 20},
            {"Exercise": "Bench press", "Sets": 1, "Reps": 8, "Weight": 25},
            {"Exercise": "Row", "Sets": 1, "Reps": 5, "Weight": 30},
        ]
        try:
            database.initialize_database(db_path=self.db_path)
            database.save_workout_plan("Push Day", exercises, db_path=self.db_path)
        except Exception:
            self.directory.cleanup()
            raise

    def weekly_progress(self, reference_date: date) -> dict[str, int | float]:
        start, end = get_week_boundaries_utc(reference_date)
        return database.load_weekly_progress(start, end, db_path=self.db_path)


class DemoSessionStore:
    """Match browser cookies to active sessions in this API process."""

    def __init__(self):
        self._sessions: dict[str, DemoSession] = {}
        self._lock = Lock()

    def _remove_expired(self, now: float):
        for token, session in list(self._sessions.items()):
            # A request that started before expiry still needs its file.
            if session.expires_at <= now and session.active_requests == 0:
                session.directory.cleanup()
                del self._sessions[token]

    @contextmanager
    def visit(self, token: str = "") -> Iterator[tuple[str, DemoSession]]:
        # Look up the cookie in memory so visitors can never supply a file path.
        with self._lock:
            now = monotonic()
            self._remove_expired(now)
            session = self._sessions.get(token)
            if session is None or session.expires_at <= now:
                if len(self._sessions) >= MAX_SESSIONS:
                    raise DemoFullError
                token = token_urlsafe(32)
                session = DemoSession()
                self._sessions[token] = session
            session.active_requests += 1

        # Let other visitors use their databases while this request runs.
        try:
            yield token, session
        finally:
            with self._lock:
                session.active_requests -= 1
                self._remove_expired(monotonic())

    def close(self):
        for session in self._sessions.values():
            session.directory.cleanup()
        self._sessions.clear()
