"""Translate routine requests and responses to the existing workout library format."""

from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

import database


# Keep counts exact when they travel through JavaScript numbers and SQLite integers.
MAX_SAFE_INTEGER = 2**53 - 1


class Exercise(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, strict=True, extra="forbid")

    exercise: str = Field(min_length=1)
    sets: int = Field(gt=0, le=MAX_SAFE_INTEGER)
    reps: int = Field(gt=0, le=MAX_SAFE_INTEGER)
    weight: float = Field(ge=0, allow_inf_nan=False, description="Target weight in kg")


class NewPlan(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    name: str = Field(min_length=1)
    exercises: list[Exercise] = Field(min_length=1)


class SavedPlan(NewPlan):
    id: int


def save_plan(plan: NewPlan, db_path: Path) -> SavedPlan:
    rows = []
    for item in plan.exercises:
        rows.append({
            "Exercise": item.exercise,
            "Sets": item.sets,
            "Reps": item.reps,
            "Weight": item.weight,
        })

    # One save keeps the plan and all of its exercises in the same transaction.
    plan_id = database.save_workout_plan(plan.name, rows, db_path=db_path)
    return SavedPlan(id=plan_id, name=plan.name, exercises=plan.exercises)


def load_plans(db_path: Path) -> list[SavedPlan]:
    plans = []
    for plan in database.load_workout_plans(db_path=db_path):
        # Two rows can have the same exercise name but different targets.
        exercises = []
        for row in plan["Exercises"]:
            exercises.append(Exercise(
                exercise=row["Exercise"],
                sets=row["Sets"],
                reps=row["Reps"],
                weight=row["Weight"],
            ))
        plans.append(SavedPlan(id=plan["id"], name=plan["Plan Name"], exercises=exercises))
    return plans
