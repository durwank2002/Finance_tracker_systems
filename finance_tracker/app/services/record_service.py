"""
record_service.py - All DB operations for financial records.
MySQL note: role comparison uses string .value, type filter uses string value.
"""
from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional

from app.models.record import FinancialRecord, RecordType
from app.models.user import User, UserRole
from app.schemas.record import RecordCreate, RecordUpdate, RecordListResponse


def create_record(data: RecordCreate, user: User, db: Session) -> FinancialRecord:
    """ """
    record = FinancialRecord(
        user_id=user.id,
        amount=data.amount,
        type=data.type.value,      # store as plain string in mysql
        category=data.category,
        date=data.date,
        notes=data.notes,
    )
    try:
        db.add(record)
        db.commit()
        db.refresh(record)
        if record.created_at is None:
            record.created_at = datetime.utcnow()
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while creating record",
        ) from exc
    return record


def get_records(
    user: User,
    db: Session,
    record_type: Optional[RecordType] = None,
    category: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 10,
) -> RecordListResponse:
    """

    """
    query = db.query(FinancialRecord)

    
    if user.role != UserRole.admin.value:
        query = query.filter(FinancialRecord.user_id == user.id)

    # Apply Allfilters
    if record_type:
        query = query.filter(FinancialRecord.type == record_type.value)
    if category:
        query = query.filter(FinancialRecord.category.ilike(f"%{category}%"))
    if start_date:
        query = query.filter(FinancialRecord.date >= start_date)
    if end_date:
        query = query.filter(FinancialRecord.date <= end_date)
    if search:
        query = query.filter(
            FinancialRecord.notes.ilike(f"%{search}%") |
            FinancialRecord.category.ilike(f"%{search}%")
        )

    total = query.count()

    records = (
        query.order_by(FinancialRecord.date.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return RecordListResponse(total=total, page=page, page_size=page_size, records=records)


def get_record_by_id(record_id: int, user: User, db: Session) -> FinancialRecord:
    """ """
    record = db.query(FinancialRecord).filter(FinancialRecord.id == record_id).first()

    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")

    if user.role != UserRole.admin.value and record.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    return record


def update_record(record_id: int, data: RecordUpdate, user: User, db: Session) -> FinancialRecord:
    """ """
    record = get_record_by_id(record_id, user, db)

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        
        if hasattr(value, "value"):
            value = value.value
        setattr(record, field, value)

    try:
        db.commit()
        db.refresh(record)
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while updating record",
        ) from exc
    return record


def delete_record(record_id: int, user: User, db: Session) -> dict:
    """ """
    record = get_record_by_id(record_id, user, db)
    try:
        db.delete(record)
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while deleting record",
        ) from exc
    return {"message": f"Record {record_id} deleted successfully"}
