from fastapi import APIRouter

from app.db import insert_group
from app.models import Group, GroupCreate
from app.services import require_group

router = APIRouter(tags=["groups"])


@router.post("/groups", status_code=201, response_model=Group)
def post_group(payload: GroupCreate):
    group_id = insert_group(payload.name, payload.participants)
    return Group(id=group_id, **payload.model_dump())


@router.get("/groups/{group_id}", response_model=Group)
def read_group(group_id: int):
    return require_group(group_id)
