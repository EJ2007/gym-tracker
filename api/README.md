# Gym Tracker local API

From the project root with Python 3.12 and the project virtual environment active, run

```sh
python -m pip install -r requirements-api.txt
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Open [GET /api/health](http://127.0.0.1:8000/api/health). Expect HTTP 200
and `{"status":"ok"}`. This checks that FastAPI answers requests. It opens
no database. Stop the server with Ctrl+C.

The dashboard still reads fictional data from `frontend/app/sample.ts`.
The API has no workout routes or visitor sessions yet.

## Tests

From the project root, run

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The health test runs in process. The `demo_db` fixture creates a temporary
SQLite file and blocks connections outside the test directory. Pass its path
explicitly, for example `database.load_workout_plans(db_path=demo_db)`.
Omitting the path selects the local Streamlit default. Future demo routes
must supply the path selected by the server for that visitor.
