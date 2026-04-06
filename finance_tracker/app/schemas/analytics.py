"""
analytics.py(schemas)-Response shapes for all analytics endpoints.
"""
from pydantic import BaseModel
from typing import List


class BalanceSummary(BaseModel):
    total_income: float
    total_expenses: float
    current_balance: float


class MonthlySummaryItem(BaseModel):
    year: int
    month: int
    income: float
    expenses: float
    balance: float


class CategoryBreakdownItem(BaseModel):
    category: str
    type: str
    total: float
    count: int


class RecentTransaction(BaseModel):
    id: int
    amount: float
    type: str
    category: str
    date: str
    notes: str | None

    class Config:
        from_attributes = True
