from datetime import date

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

import database
from api import demo
from api.main import COOKIE_NAME, app, get_demo_session, lifespan


pytestmark = pytest.mark.usefixtures("session_files")


@pytest.fixture
def probe():
    # Exercise the real session dependency without adding a route to the app.
    test_app = FastAPI(lifespan=lifespan)
    visits = []

    @test_app.post("/api/probe")
    def record_visit(session: demo.DemoSession = Depends(get_demo_session)):
        visits.append(session)

    with TestClient(test_app, base_url="https://testserver") as client:
        yield client, visits


def test_returning_visitor_keeps_one_plan_and_an_empty_week(probe):
    client, visits = probe
    first = client.post("/api/probe")
    assert first.status_code == 200
    assert "HttpOnly" in first.headers["set-cookie"]
    assert "Secure" in first.headers["set-cookie"]
    assert "no-store" in first.headers["cache-control"]

    again = client.post("/api/probe")
    assert again.status_code == 200
    assert "set-cookie" not in again.headers
    assert visits[0] is visits[1]
    session = visits[1]
    plans = database.load_workout_plans(db_path=session.db_path)
    assert [plan["Plan Name"] for plan in plans] == ["Push Day"]
    assert plans[0]["Exercises"] == [
        {"Exercise": "Bench press", "Sets": 1, "Reps": 10, "Weight": 20},
        {"Exercise": "Bench press", "Sets": 1, "Reps": 8, "Weight": 25},
        {"Exercise": "Row", "Sets": 1, "Reps": 5, "Weight": 30},
    ]
    assert session.weekly_progress(date(2026, 12, 16)) == {
        "workouts": 0, "volume_kg": 0, "duration_seconds": 0,
    }


def test_unknown_cookie_gets_fresh_storage(probe):
    client, visits = probe
    client.post("/api/probe")
    first = visits[0].db_path
    database.save_preferred_weight_unit("lb", db_path=first)

    # A request cannot select a database by sending a filename as its cookie.
    client.cookies.clear()
    response = client.post("/api/probe", headers={"cookie": f"{COOKIE_NAME}=workouts.db"})
    assert response.status_code == 200
    assert client.cookies[COOKIE_NAME] != "workouts.db"
    second = visits[1].db_path
    assert first != second
    assert database.load_preferred_weight_unit(db_path=second) == "kg"
    assert database.load_preferred_weight_unit(db_path=first) == "lb"


def test_expiry_preserves_in_flight_requests(monkeypatch):
    now = 0
    monkeypatch.setattr(demo, "monotonic", lambda: now)
    sessions = demo.DemoSessionStore()
    try:
        with sessions.visit() as (token, first):
            now = demo.SESSION_SECONDS
            with sessions.visit(token) as (new_token, second):
                assert token != new_token
                assert first.db_path != second.db_path
                assert first.db_path.exists()
        assert not first.db_path.exists()
        assert second.db_path.exists()
    finally:
        sessions.close()
    assert not second.db_path.exists()


def test_failed_seed_removes_partial_database(tmp_path, monkeypatch):
    def fail_to_save(*args, **kwargs):
        raise RuntimeError("Sample plan failed")

    monkeypatch.setattr(database, "save_workout_plan", fail_to_save)
    with pytest.raises(RuntimeError, match="Sample plan failed"):
        demo.DemoSession()
    assert not list(tmp_path.iterdir())


def test_capacity_preserves_existing_visitors(probe, monkeypatch):
    monkeypatch.setattr(demo, "MAX_SESSIONS", 1)
    client, visits = probe
    assert client.post("/api/probe").status_code == 200
    assert client.post("/api/probe").status_code == 200
    client.cookies.clear()
    assert client.post("/api/probe").status_code == 503
    assert len(visits) == 2


def test_health_stays_independent_and_probe_stays_private(tmp_path):
    with TestClient(app) as client:
        assert client.get("/api/health").status_code == 200
        assert client.post("/api/probe").status_code == 404
        assert not client.cookies
        assert not list(tmp_path.iterdir())
