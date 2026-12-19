import database


def test_demo_databases_keep_plans_and_units_separate(demo_db, tmp_path):
    other = tmp_path / "other.db"
    database.initialize_database(db_path=other)

    bench = {"Exercise": "Bench press", "Sets": 1, "Reps": 10, "Weight": 20}
    squat = {"Exercise": "Squat", "Sets": 1, "Reps": 10, "Weight": 60}
    database.save_workout_plan("Push Day", [bench], db_path=demo_db)
    database.save_preferred_weight_unit("lb", db_path=demo_db)

    # Saving a plan or changing units in one file must leave the other untouched.
    assert database.load_workout_plans(db_path=other) == []
    assert database.load_preferred_weight_unit(db_path=other) == "kg"

    database.save_workout_plan("Leg Day", [squat], db_path=other)
    # Both plans have ID 1, so check the contents to catch a mix-up between files.
    assert database.load_workout_plans(db_path=demo_db) == [
        {"id": 1, "Plan Name": "Push Day", "Exercises": [bench]}
    ]
    assert database.load_preferred_weight_unit(db_path=demo_db) == "lb"
    assert database.load_workout_plans(db_path=other) == [
        {"id": 1, "Plan Name": "Leg Day", "Exercises": [squat]}
    ]
