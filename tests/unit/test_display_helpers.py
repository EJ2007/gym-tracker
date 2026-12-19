import pytest
from display_helpers import exercises_for_display


# Fixture - sample testing data

@pytest.fixture
def exercises():
    return [
        {
            "Exercise": "Bench Press",
            "Sets": 3,
            "Reps": 10,
            "Weight": 60
        }
    ]


# Testing function definitions 

def test_display_pounds(exercises):
    unit = "lb"

    result = exercises_for_display(exercises, unit)

    assert result[0]["Weight"] == 132.28


def test_display_kg(exercises):
    unit = "kg"

    result = exercises_for_display(exercises, unit)

    assert result[0]["Weight"] == 60


def test_original_weight_unchanged(exercises):
    unit = "lb"

    # Save the number first because a second name for the list would share any changes.
    original_weight = exercises[0]["Weight"]

    exercises_for_display(exercises, unit)

    assert original_weight == exercises[0]["Weight"]


def test_creates_new_dictionary(exercises):
    unit = "lb"
    
    result = exercises_for_display(exercises, unit)

    assert result[0] is not exercises[0]

def test_empty_exercise_list():
    unit = "lb"
    exercises = []

    result = exercises_for_display(exercises, unit)

    assert result == []

def test_multiple_exercises_preserve_order():
    unit = "lb"
    exercises = [
        {
            "Exercise": "Bench Press",
            "Sets": 3,
            "Reps": 10,
            "Weight": 60
        },
        {
            "Exercise": "Chest Fly",
            "Sets": 3,
            "Reps": 12,
            "Weight": 20
        },
        {
            "Exercise": "Squat",
            "Sets": 4,
            "Reps": 8,
            "Weight": 80
        }
    ]

    result = exercises_for_display(exercises, unit)

    assert len(result) == 3
    assert [exercise["Exercise"] for exercise in result] == ["Bench Press", "Chest Fly", "Squat"]
    assert [exercise["Weight"] for exercise in result]== [132.28, 44.09, 176.37]
    assert [exercise["Weight"] for exercise in exercises] == [60, 20, 80]

