from datetime import date, timedelta

import database
from week_helpers import get_week_boundaries_utc


def test_empty_week_returns_zero(demo_db):
    current_date = date(2026, 12, 16)

    week_start, week_end = get_week_boundaries_utc(current_date)
    weekly_progress = database.load_weekly_progress(week_start, week_end, db_path=demo_db)

    assert weekly_progress["workouts"] == 0
    assert weekly_progress["volume_kg"] == 0
    assert weekly_progress["duration_seconds"] == 0


def test_two_sets_count_duration_once(demo_db):
    current_date = date(2026, 12, 16)
    session_key = "test-session-1"
    plan_name = "Push Day"
    week_start, week_end = get_week_boundaries_utc(current_date)
    started_at = week_start + timedelta(days=2)
    finished_at = started_at + timedelta(minutes=30)
    workout = {
        "session_key": session_key,
        "Plan Name": plan_name,
        "started_at": started_at
    }
    sets = [
        {
            "Exercise": "Bench Press",
            "Set": 1,
            "Reps": 10,
            "Weight": 20,
            "Completed": True
        },
        {
            "Exercise": "Bench Press",
            "Set": 2,
            "Reps": 8,
            "Weight": 25,
            "Completed": True
        }
    ]

    database.save_completed_workout(
        workout, sets, finished_at, db_path=demo_db
    )

    weekly_progress = database.load_weekly_progress(
        week_start, week_end, db_path=demo_db
    )

    assert weekly_progress["workouts"] == 1
    assert weekly_progress["volume_kg"] == 400
    assert weekly_progress["duration_seconds"] == 1800


def test_incomplete_sets_are_excluded(demo_db):
    current_date = date(2026, 12, 16)
    session_key = "test-session-1"
    plan_name = "Push Day"
    week_start, week_end = get_week_boundaries_utc(current_date)
    started_at = week_start + timedelta(days=2)
    finished_at = started_at + timedelta(minutes=30)
    workout = {
        "session_key": session_key,
        "Plan Name": plan_name,
        "started_at": started_at
    }
    sets = [
        {
            "Exercise": "Bench Press",
            "Set": 1,
            "Reps": 10,
            "Weight": 20,
            "Completed": True
        },
        {
            "Exercise": "Bench Press",
            "Set": 2,
            "Reps": 8,
            "Weight": 25,
            "Completed": False
        },
        {
            "Exercise": "Bench Press",
            "Set": 3,
            "Reps": 5,
            "Weight": 40,
            "Completed": True
        }
    ]

    database.save_completed_workout(
        workout, sets, finished_at, db_path=demo_db
    )

    weekly_progress = database.load_weekly_progress(
        week_start, week_end, db_path=demo_db
    )

    assert weekly_progress["workouts"] == 1
    assert weekly_progress["volume_kg"] == 400
    assert weekly_progress["duration_seconds"] == 1800