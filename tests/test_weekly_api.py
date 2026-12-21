from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

import database
from api import main


WEEKLY = "/api/progress/weekly"
EMPTY = {"workouts": 0, "volume_kg": 0, "duration_seconds": 0}


@pytest.fixture
def client(session_files):
    with TestClient(main.app) as browser:
        yield browser


@pytest.mark.parametrize("invalid", ["", "2026-02-29", "20261216", "2026-W51-3", "9999-12-31"])
def test_bad_date_does_not_use_a_demo_slot(client, tmp_path, invalid):
    response = client.get(WEEKLY, params={"date": invalid})
    assert response.status_code == 422
    assert "date" in response.json()["detail"]
    assert not client.cookies
    assert not list(tmp_path.iterdir())


def test_weekly_totals_follow_the_visitor_and_date(client, tmp_path, monkeypatch):
    # Monday in UTC is still Sunday evening in Toronto.
    now = datetime(2026, 12, 21, 3, 0, tzinfo=timezone.utc)

    class FixedClock:
        @staticmethod
        def now(tz):
            return now.astimezone(tz)

    monkeypatch.setattr(main, "datetime", FixedClock)
    first = client.get(WEEKLY)
    assert first.status_code == 200
    assert first.json() == EMPTY
    assert main.COOKIE_NAME in client.cookies
    assert first.headers["cache-control"] == "private, no-store"

    # Add a single fictional set directly because the demo has no save route yet.
    path, = tmp_path.glob("*/demo.db")
    workout = {"Plan Name": "Push Day", "session_key": "weekly-test", "started_at": now}
    bench = {"Exercise": "Bench press", "Completed": True, "Set": 1, "Reps": 10, "Weight": 20}
    database.save_completed_workout(workout, [bench], now + timedelta(minutes=15), db_path=path)

    expected = {"workouts": 1, "volume_kg": 200, "duration_seconds": 900}
    assert client.get(WEEKLY).json() == expected
    assert client.get(WEEKLY, params={"date": "2026-12-16"}).json() == expected
    assert client.get(WEEKLY, params={"date": "2026-12-21"}).json() == EMPTY

    client.cookies.clear()
    assert client.get(WEEKLY).json() == EMPTY
