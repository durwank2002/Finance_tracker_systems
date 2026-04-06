"""
record.py(schemas)-Pydantic models for financial record API validation.
MySQL note: type field is stored/returned as plain string.
"""
from pydantic import BaseModel, field_validator
from datetime import date as date_type, datetime
from typing import Optional
from app.models.record import RecordType


class RecordCreate(BaseModel):
    amount: float
    type: RecordType
    category: str
    date: date_type
    notes: Optional[str] = None

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError("Amount must be greater than 0")
        return v

    @field_validator("category")
    @classmethod
    def category_not_empty(cls, v):
        if not v.strip():
            raise ValueError("Category cannot be empty")
        return v.strip()


class RecordUpdate(BaseModel):
    amount: Optional[float] = None
    type: Optional[RecordType] = None
    category: Optional[str] = None
    date: Optional[date_type] = None
    notes: Optional[str] = None

    @field_validator("amount")
    @classmethod
    def amount_positive(cls, v):
        if v is not None and v <= 0:
            raise ValueError("Amount must be greater than 0")
        return v


class RecordResponse(BaseModel):
    id: int
    user_id: int
    amount: float
    type: str           # Plain string from MySQL VARCHAR column
    category: str
    date: date_type
    notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class RecordListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    records: list[RecordResponse]
