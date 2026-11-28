"""Shared pytest fixtures spinning isolated SQLite FTS5 databases cleanly per test."""

from __future__ import annotations

import os
from pathlib import Path
import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def isolated_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    db_file = tmp_path / "bhaavbol_test.db"
    monkeypatch.setenv("BHAAVBOL_DB_PATH", str(db_file))
    monkeypatch.setenv("BHAAVBOL_IGNORE_DOTENV", "1")
    # Clear cloud keys by default so every unit test runs in strict keyless mode
    for key in ("SARVAM_API_KEY", "DEEPGRAM_API_KEY", "GROQ_API_KEY"):
        monkeypatch.delenv(key, raising=False)

    from backend.db import init_db

    init_db(db_file)
    return db_file


@pytest.fixture()
def client(isolated_db: Path) -> TestClient:
    from backend.app import create_app

    app = create_app()
    with TestClient(app) as tc:
        yield tc
