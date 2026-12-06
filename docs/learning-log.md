# Gym Tracker learning log

Copy the template below into **Entries** after each lesson. Put the newest
entry first. A sentence per question is enough. If a check is still pending,
say so and leave it as the next step.

## Template

```markdown
### YYYY-MM-DD | Lesson topic

- **Built** What changed, and which files did I work in?
- **Learned** How does it work? What problem did I solve, and why this approach?
- **Tested** What did I run or try? What did I expect, and what actually happened?
- **Next** What is the first thing I want to try when I come back?
```

## Entries

### 2026-12-05 | Robot Framework conversion tests

- **Built** I wrote two tests in [conversions.robot](../tests/robot/conversions.robot) for converting kilograms to pounds and back.
- **Learned** Robot exposes Python functions as keywords, and its suggested keyword names helped me correct a typo in `Should Be Equal As Numbers`.
- **Tested** I compared a deliberate failure with a passing run in the output, log and report, and the latest run shows both tests passed.
- **Next** Document how to install and run the tests, then trace a workout from the library to Home.

### 2026-12-04 | First pytest tests for weight conversions

- **Built** I wrote conversion tests in [test_units.py](../tests/unit/test_units.py), and we expanded coverage to decimal weights, round trips, input increments, and labels.
- **Learned** I import `pytest` and the module I'm testing, define a function like `def test_name():`, and use `assert` to compare `module.function(arguments)` with an expected value.
- **Tested** My first six tests passed, and after I corrected the deliberately incorrect expectation, all 16 cases passed together.
- **Next** Test the same conversion in Robot Framework and inspect the HTML report.

### 2026-11-16 | Weekly progress on Home

- **Built** [Home](../home.py) now shows the week's completed workouts, volume,
  and duration using [a SQLite query](../database.py).
- **Learned** Joining one workout to three sets repeats its duration three times.
  Summing duration once per workout and volume once per set avoids that mistake.
- **Tested** In a temporary database, two 30-minute workouts showed 1.00 hour
  and 700.0 kg as expected. Switching to pounds showed 1,543.2 lb.
- **Next** Write a first pytest test for a conversion in [units.py](../units.py).
