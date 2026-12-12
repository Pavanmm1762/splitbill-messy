"""SQLite persistence with bound parameters and explicit connection lifetimes."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager

from app.config import database_path

SCHEMA = """
CREATE TABLE IF NOT EXISTS groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS members (
    group_id INTEGER NOT NULL REFERENCES groups(id),
    name TEXT NOT NULL, position INTEGER NOT NULL,
    UNIQUE(group_id, name), UNIQUE(group_id, position)
);
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_id INTEGER NOT NULL REFERENCES groups(id),
    payer TEXT NOT NULL, amount TEXT NOT NULL, description TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS expense_shares (
    expense_id INTEGER NOT NULL REFERENCES expenses(id),
    name TEXT NOT NULL, position INTEGER NOT NULL,
    UNIQUE(expense_id, name), UNIQUE(expense_id, position)
);
CREATE INDEX IF NOT EXISTS expenses_group_idx ON expenses(group_id);
"""


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(database_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def initialize_database() -> None:
    with get_conn() as conn:
        conn.executescript(SCHEMA)


def insert_group(name: str, participants: list[str]) -> int:
    with get_conn() as conn:
        group_id = conn.execute("INSERT INTO groups (name) VALUES (?)", (name,)).lastrowid
        conn.executemany(
            "INSERT INTO members (group_id, name, position) VALUES (?, ?, ?)",
            [(group_id, person, index) for index, person in enumerate(participants)],
        )
        return group_id


def get_group(group_id: int) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT id, name FROM groups WHERE id = ?", (group_id,)).fetchone()
        if row is None:
            return None
        people = conn.execute(
            "SELECT name FROM members WHERE group_id = ? ORDER BY position", (group_id,)
        ).fetchall()
        return {
            "id": row["id"],
            "name": row["name"],
            "participants": [person["name"] for person in people],
        }


def insert_expense(
    group_id: int, payer: str, amount: str, description: str, participants: list[str]
) -> int:
    with get_conn() as conn:
        expense_id = conn.execute(
            "INSERT INTO expenses (group_id, payer, amount, description) VALUES (?, ?, ?, ?)",
            (group_id, payer, amount, description),
        ).lastrowid
        conn.executemany(
            "INSERT INTO expense_shares (expense_id, name, position) VALUES (?, ?, ?)",
            [(expense_id, person, index) for index, person in enumerate(participants)],
        )
        return expense_id


def list_expenses(group_id: int) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, payer, amount, description FROM expenses WHERE group_id = ? ORDER BY id",
            (group_id,),
        ).fetchall()
        shares = conn.execute(
            "SELECT s.expense_id, s.name FROM expense_shares s "
            "JOIN expenses e ON e.id = s.expense_id "
            "WHERE e.group_id = ? ORDER BY s.expense_id, s.position",
            (group_id,),
        ).fetchall()
    people = {}
    for share in shares:
        people.setdefault(share["expense_id"], []).append(share["name"])
    return [{**dict(row), "participants": people.get(row["id"], [])} for row in rows]
