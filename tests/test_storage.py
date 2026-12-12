import sqlite3

import pytest

from app.db import get_conn, insert_group


def test_failed_group_write_is_rolled_back(client):
    with pytest.raises(sqlite3.IntegrityError):
        insert_group("Duplicate members", ["Dev", "Dev"])
    with get_conn() as conn:
        assert conn.execute("SELECT COUNT(*) FROM groups").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM members").fetchone()[0] == 0
    assert (
        client.post("/groups", json={"name": "Valid", "participants": ["Dev"]}).status_code == 201
    )


def test_connection_closes_after_use(client):
    with get_conn() as conn:
        assert conn.execute("SELECT 1").fetchone()[0] == 1
    with pytest.raises(sqlite3.ProgrammingError):
        conn.execute("SELECT 1")
