"""
analytics_services.py(services)-All analytics/reporting logic.
MySQL note: type is stored as a plain string, so comparisons use .value.
MySQL's extract() works the same as PostgreSQL for year/month.
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from typing import List

from app.models.record import FinancialRecord, RecordType
from app.models.user import User, UserRole
from app.schemas.analytics import (
    BalanceSummary,
    MonthlySummaryItem,
    CategoryBreakdownItem,
    RecentTransaction,
)


def _base_query(user: User, db: Session):
    """ """
    query = db.query(FinancialRecord)
    if user.role != UserRole.admin.value:
        query = query.filter(FinancialRecord.user_id == user.id)
    return query


def get_balance_summary(user: User, db: Session) -> BalanceSummary:
    """ """
    query = _base_query(user, db)

    total_income = (
        query.filter(FinancialRecord.type == RecordType.income.value)
        .with_entities(func.coalesce(func.sum(FinancialRecord.amount), 0))
        .scalar()
    )
    total_expenses = (
        query.filter(FinancialRecord.type == RecordType.expense.value)
        .with_entities(func.coalesce(func.sum(FinancialRecord.amount), 0))
        .scalar()
    )

    return BalanceSummary(
        total_income=round(float(total_income), 2),
        total_expenses=round(float(total_expenses), 2),
        current_balance=round(float(total_income) - float(total_expenses), 2),
    )


def get_monthly_summary(user: User, db: Session) -> List[MonthlySummaryItem]:
    """ """
    query = _base_query(user, db)

    rows = (
        query.with_entities(
            extract("year", FinancialRecord.date).label("year"),
            extract("month", FinancialRecord.date).label("month"),
            FinancialRecord.type,
            func.sum(FinancialRecord.amount).label("total"),
        )
        .group_by("year", "month", FinancialRecord.type)
        .order_by("year", "month")
        .all()
    )

    summary_map = {}
    for row in rows:
        key = (int(row.year), int(row.month))
        if key not in summary_map:
            summary_map[key] = {"income": 0.0, "expenses": 0.0}
        if row.type == RecordType.income.value:
            summary_map[key]["income"] = round(float(row.total), 2)
        else:
            summary_map[key]["expenses"] = round(float(row.total), 2)

    result = []
    for (year, month), totals in sorted(summary_map.items()):
        result.append(
            MonthlySummaryItem(
                year=year,
                month=month,
                income=totals["income"],
                expenses=totals["expenses"],
                balance=round(totals["income"] - totals["expenses"], 2),
            )
        )
    return result


def get_category_breakdown(user: User, db: Session) -> List[CategoryBreakdownItem]:
    """ """
    query = _base_query(user, db)

    rows = (
        query.with_entities(
            FinancialRecord.category,
            FinancialRecord.type,
            func.sum(FinancialRecord.amount).label("total"),
            func.count(FinancialRecord.id).label("count"),
        )
        .group_by(FinancialRecord.category, FinancialRecord.type)
        .order_by(func.sum(FinancialRecord.amount).desc())
        .all()
    )

    return [
        CategoryBreakdownItem(
            category=row.category,
            type=row.type,          # Alrwady string as a Mysql
            total=round(float(row.total), 2),
            count=row.count,
        )
        for row in rows
    ]


def get_recent_transactions(user: User, db: Session, limit: int = 10) -> List[RecentTransaction]:
    """ """
    query = _base_query(user, db)

    records = (
        query.order_by(FinancialRecord.date.desc(), FinancialRecord.created_at.desc())
        .limit(limit)
        .all()
    )

    return [
        RecentTransaction(
            id=r.id,
            amount=r.amount,
            type=r.type,            # Already a string in mysql
            category=r.category,
            date=str(r.date),
            notes=r.notes,
        )
        for r in records
    ]
