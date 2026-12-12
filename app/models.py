"""Validated API request and response schemas."""

from typing import Annotated

from pydantic import BaseModel, Field, StrictStr, field_validator

from app.currency_utils import to_paise

Name = Annotated[StrictStr, Field(min_length=1)]
People = Annotated[list[Name], Field(min_length=1)]


def validate_people(people: list[str]) -> list[str]:
    if any(not person.strip() for person in people):
        raise ValueError("participant names must not be blank")
    if len(set(people)) != len(people):
        raise ValueError("participants must be unique")
    return people


class GroupCreate(BaseModel):
    name: Name
    participants: People

    @field_validator("name")
    @classmethod
    def nonblank_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("name must not be blank")
        return value

    @field_validator("participants")
    @classmethod
    def valid_people(cls, value: list[str]) -> list[str]:
        return validate_people(value)


class ExpenseCreate(BaseModel):
    payer: Name
    amount: StrictStr
    description: StrictStr = ""
    participants: People | None = None

    @field_validator("payer")
    @classmethod
    def nonblank_payer(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("payer must not be blank")
        return value

    @field_validator("amount")
    @classmethod
    def valid_amount(cls, value: str) -> str:
        to_paise(value)
        return value

    @field_validator("participants")
    @classmethod
    def valid_people(cls, value: list[str] | None) -> list[str] | None:
        return None if value is None else validate_people(value)


class Group(GroupCreate):
    id: int


class Expense(BaseModel):
    id: int
    payer: str
    amount: str
    description: str
    participants: list[str]


class Transfer(BaseModel):
    from_: str = Field(alias="from")
    to: str
    amount: str


class Settlement(BaseModel):
    transfers: list[Transfer]


class Summary(BaseModel):
    summary: str
