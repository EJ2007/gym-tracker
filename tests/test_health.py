import sqlite3
from unittest.mock import patch

from fastapi.testclient import TestClient


def test_health_does_not_open_sqlite():
    # Block SQLite before loading the app to catch database access during startup too.
    with patch.object(sqlite3, "connect") as connect:
        connect.side_effect = AssertionError("Unexpected SQLite access")
        from api.main import app

        with TestClient(app) as client:
            response = client.get("/api/health")

        connect.assert_not_called()
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
