import sqlite3
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

import database


@pytest.fixture
def isolated_sqlite(tmp_path, monkeypatch):
    """Block SQLite connections outside the current test directory."""
    # Keep the original function so the safety check won't call itself.
    connect = sqlite3.connect

    def connect_in_tmp(path, *args, **kwargs):
        # Resolve links before checking the folder to protect the user's workouts.db.
        if not Path(path).resolve().is_relative_to(tmp_path.resolve()):
            pytest.fail("Demo test attempted to open a database outside tmp_path")
        return connect(path, *args, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", connect_in_tmp)


@pytest.fixture
def session_files(tmp_path, isolated_sqlite, monkeypatch):
    # Keep each visitor's database inside the folder allowed by the SQLite safety check.
    from api import demo

    monkeypatch.setattr(demo, "TemporaryDirectory", partial(TemporaryDirectory, dir=tmp_path))


@pytest.fixture
def demo_db(tmp_path, isolated_sqlite):
    """Provide an empty demo database inside the protected test directory."""
    path = tmp_path / "demo.db"
    database.initialize_database(db_path=path)
    return path
