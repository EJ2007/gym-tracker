# Gym Tracker local API

From the project root with Python 3.12 and the project virtual environment active, run

```sh
python -m pip install -r requirements-api.txt
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Open [GET /api/health](http://127.0.0.1:8000/api/health). Expect HTTP 200
and `{"status":"ok"}`. This checks that FastAPI answers requests. It opens
no database. Stop the server with Ctrl+C.

## Weekly progress

[GET /api/progress/weekly](http://127.0.0.1:8000/api/progress/weekly) defaults
to today in Toronto. Supply [a date](http://127.0.0.1:8000/api/progress/weekly?date=2026-12-16)
in `YYYY-MM-DD` format to select another Monday–Sunday week. A workout counts
in the week when it started. A new visitor gets HTTP 200 and an empty week.

```json
{"workouts": 0, "volume_kg": 0.0, "duration_seconds": 0.0}
```

An [invalid date](http://127.0.0.1:8000/api/progress/weekly?date=2026-02-29)
returns HTTP 422 with a message naming the date field before creating a session.

## Local demo sessions

[The session store](demo.py) gives each new visitor a temporary SQLite
database with one fictional Push Day plan and no completed workouts.
The two bench sets have different targets. The third set is a row.
Opening the same session again keeps the plan and any changes.

The [FastAPI dependency](main.py) looks up an opaque `gym_demo` cookie
in server memory. A missing or unknown cookie starts a fresh session.
The weekly route uses this dependency. The health check skips it.
Each session's `weekly_progress(date)` uses the Toronto week helpers
and passes the session's file explicitly to the existing SQLite query.

Use one local API process. Sessions expire one hour after creation.
Expired files are removed on demo requests once no request is using them.
Normal shutdown removes all stores. Restarting loses all demo sessions.
At 32 live stores, new visitors get HTTP 503 until space is available.
These are local limits. Hosted storage, cleanup and browser isolation
still need verification before sharing.

## Tests

From the project root, run

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

To check return visits, isolation, expiry and cleanup without a server, run

```sh
python -m pytest -q tests/test_demo_sessions.py tests/test_weekly_api.py
```

The `isolated_sqlite` fixture blocks connections outside the test directory.
The `demo_db` fixture uses it to create an empty SQLite file. Pass its path
explicitly, for example `database.load_workout_plans(db_path=demo_db)`.
Omitting the path selects the local Streamlit default. Future demo routes
must supply the path selected by the server for that visitor.
