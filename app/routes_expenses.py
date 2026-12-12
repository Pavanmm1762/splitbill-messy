from fastapi import APIRouter

from app.models import Expense, ExpenseCreate, Settlement, Summary
from app.services import group_settlement, group_summary, record_expense

router = APIRouter(tags=["expenses"])


@router.post("/groups/{group_id}/expenses", status_code=201, response_model=Expense)
def post_expense(group_id: int, payload: ExpenseCreate):
    return record_expense(group_id, payload)


@router.get("/groups/{group_id}/settlement", response_model=Settlement)
def read_settlement(group_id: int):
    return {"transfers": group_settlement(group_id)}


@router.get("/groups/{group_id}/summary", response_model=Summary)
def read_summary(group_id: int):
    return {"summary": group_summary(group_id)}
