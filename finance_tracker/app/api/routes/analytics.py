"""
analytics.py (routes) - The system provides access to analytics and reporting functions through read-only endpoints.
All users to authenticate their identity. Users with all roles have access to their personal analytical data.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.models.user import User
from app.schemas.analytics import (
    BalanceSummary,
    MonthlySummaryItem,
    CategoryBreakdownItem,
    RecentTransaction,
)
from app.services import analytics_service
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary", response_model=BalanceSummary)
def get_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get overall Financial summery.
    Returns: total incomes, total expences, current balance.
    """
    return analytics_service.get_balance_summary(current_user, db)


@router.get("/monthly", response_model=List[MonthlySummaryItem])
def get_monthly(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get income vs expenses broken down by month.
    Useful for trend analysis.
    """
    return analytics_service.get_monthly_summary(current_user, db)


@router.get("/categories", response_model=List[CategoryBreakdownItem])
def get_categories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get spending/earning breakdown by category.
    Shows which categories have the most activity.
    """
    return analytics_service.get_category_breakdown(current_user, db)


@router.get("/recent", response_model=List[RecentTransaction])
def get_recent(
    limit: int = Query(10, ge=1, le=50, description="Number of recent transactions to return"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get the most recent transactions.
    Default: last 10. Max: 50.
    """
    return analytics_service.get_recent_transactions(current_user, db, limit=limit)
