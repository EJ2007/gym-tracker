import sqlite3

import pytest
from fastapi.testclient import TestClient

from api.main import COOKIE_NAME, app


PLANS = "/api/plans"
ROW = {"exercise": "Row", "sets": 3, "reps": 8, "weight": 22.5}
CURL = {"exercise": "Curl", "sets": 2, "reps": 12, "weight": 0}


@pytest.fixture
def client(session_files):
    with TestClient(app) as browser:
        yield browser


def test_created_plan_keeps_targets_and_order_after_refresh(client):
    # Start from a POST to check that the first visit can also create the session.
    plan = {"name": " Pull Day ", "exercises": [ROW, {**CURL, "exercise": " Curl "}]}
    created = client.post(PLANS, json=plan)
    assert created.status_code == 201
    assert created.headers["cache-control"] == "private, no-store"
    assert COOKIE_NAME in client.cookies
    saved = created.json()
    assert saved == {"id": saved["id"], "name": "Pull Day", "exercises": [ROW, CURL]}

    response = client.get(PLANS)
    assert response.status_code == 200
    assert response.headers["cache-control"] == "private, no-store"
    original, added = response.json()
    assert original["name"] == "Push Day"
    assert original["id"] != saved["id"]
    assert added == saved
    assert client.get(PLANS).json() == [original, added]
    assert client.get("/api/progress/weekly").json()["workouts"] == 0


def test_two_visitors_can_have_different_plans_with_the_same_id(client):
    first_cookie = client.get("/api/progress/weekly").cookies[COOKIE_NAME]
    client.post(PLANS, json={"name": "A", "exercises": [ROW]})
    first = client.get(PLANS).json()
    client.cookies.clear()
    assert client.get(PLANS).json() == [first[0]]
    second = client.post(PLANS, json={"name": "B", "exercises": [CURL]}).json()
    assert second["id"] == first[1]["id"]
    assert client.get(PLANS).json() == [first[0], second]
    client.cookies.clear()
    client.cookies.set(COOKIE_NAME, first_cookie)
    assert client.get(PLANS).json() == first


@pytest.mark.parametrize("name", ["", "  \t "])
def test_blank_name_is_rejected_before_starting_a_session(client, tmp_path, name):
    result = client.post(PLANS, json={"name": name, "exercises": [ROW]})
    assert result.status_code == 422
    assert result.json()["detail"][0]["loc"] == ["body", "name"]
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("invalid", [
    {"exercises": []},
    {"exercises": [ROW, {**CURL, "exercise": "  "}]},
    {"exercises": [ROW, {**CURL, "sets": 0}]},
    {"exercises": [ROW, {**CURL, "reps": 1.5}]},
    {"exercises": [ROW, {**CURL, "weight": -1}]},
    {"exercises": [ROW, {**CURL, "weight": True}]},
    {"db_path": "workouts.db"},
])
def test_invalid_plan_never_saves_the_first_row_alone(client, invalid):
    original = client.get(PLANS).json()
    plan = {"name": "Pull Day", "exercises": [ROW], **invalid}
    assert client.post(PLANS, json=plan).status_code == 422
    assert client.get(PLANS).json() == original


def test_unrepresentable_weight_returns_a_field_error(client):
    body = '{"name":"Pull","exercises":[{"exercise":"Row","weight":1e999,"sets":1,"reps":8}]}'
    response = client.post(PLANS, content=body, headers={"Content-Type": "application/json"})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "exercises", 0, "weight"]


def test_storage_failure_rolls_back_the_entire_plan(client, tmp_path):
    original = client.get(PLANS).json()
    path, = tmp_path.glob("*/demo.db")
    # Force a real SQLite error after the first insert to exercise the transaction.
    connection = sqlite3.connect(path)
    try:
        connection.execute("""
            CREATE TRIGGER fail_second_row BEFORE INSERT ON plan_exercises
            WHEN NEW.position = 1 BEGIN SELECT RAISE(ABORT, 'storage failure'); END
        """)
    finally:
        connection.close()
    with pytest.raises(sqlite3.IntegrityError, match="storage failure"):
        client.post(PLANS, json={"name": "Pull Day", "exercises": [ROW, CURL]})
    assert client.get(PLANS).json() == original
