import sqlite3
from pathlib import Path

import pytest

import database


@pytest.fixture
def demo_db(tmp_path, monkeypatch):
    """Provide an empty demo database and block connections outside this test."""
    # Keep the original function so the safety check won't call itself.
    connect = sqlite3.connect

    def connect_in_tmp(path, *args, **kwargs):
        # Resolve links before checking the folder to protect the user's workouts.db.
        if not Path(path).resolve().is_relative_to(tmp_path.resolve()):
            pytest.fail("Demo test attempted to open a database outside tmp_path")
        return connect(path, *args, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", connect_in_tmp)
    path = tmp_path / "demo.db"
    database.initialize_database(db_path=path)
    return path
