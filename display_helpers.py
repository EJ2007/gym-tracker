from units import from_kg

# Shared function from workout_library and start_new_workout is refactored here
def exercises_for_display(exercises, unit):
    return [
        {
            **exercise,
            "Weight": round(from_kg(exercise["Weight"], unit), 2),
        }
        for exercise in exercises
    ]