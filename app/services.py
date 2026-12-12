"""Application operations shared by HTTP routes."""

from app import db
from app.exceptions import InvalidExpense, MissingGroup
from app.models import Expense, ExpenseCreate
from app.notifications import format_summary
from app.settlement_engine import settle


def require_group(group_id: int) -> dict:
    group = db.get_group(group_id)
    if group is None:
        raise MissingGroup("group does not exist")
    return group


def record_expense(group_id: int, payload: ExpenseCreate) -> Expense:
    group = require_group(group_id)
    members = group["participants"]
    participants = payload.participants if payload.participants is not None else members
    if payload.payer not in members or any(person not in members for person in participants):
        raise InvalidExpense("payer and participants must belong to the group")
    expense_id = db.insert_expense(
        group_id, payload.payer, payload.amount, payload.description, participants
    )
    return Expense(id=expense_id, **{**payload.model_dump(), "participants": participants})


def group_settlement(group_id: int) -> list[dict]:
    group = require_group(group_id)
    return settle(db.list_expenses(group_id), group["participants"])


def group_summary(group_id: int) -> str:
    group = require_group(group_id)
    transfers = settle(db.list_expenses(group_id), group["participants"])
    return format_summary(group["name"], transfers)
