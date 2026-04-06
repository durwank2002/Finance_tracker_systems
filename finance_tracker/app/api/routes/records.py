"""
records.py(routes):CRUD endpoints for financial records.
All routes require authentication. Role-based access is enforced via dependencies.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional

from app.db.session import get_db
from app.models.user import User
from app.models.record import RecordType
from app.schemas.record import RecordCreate, RecordUpdate, RecordResponse, RecordListResponse
from app.services import record_service
from app.utils.dependencies import get_current_user, require_analyst_or_above

router = APIRouter(prefix="/records", tags=["Financial Records"])


@router.post("", response_model=RecordResponse, status_code=201)
def create_record(
    data: RecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_analyst_or_above),
):
    """

    """
    return record_service.create_record(data, current_user, db)


@router.get("", response_model=RecordListResponse)
def list_records(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    # Filter params
    type: Optional[RecordType] = Query(None, description="Filter by income or expense"),
    category: Optional[str] = Query(None, description="Filter by category name"),
    start_date: Optional[date] = Query(None, description="Filter from this date (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Filter up to this date (YYYY-MM-DD)"),
    search: Optional[str] = Query(None, description="Search in category and notes"),
    # Pagination params
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Records per page"),
):
    """

    """
    return record_service.get_records(
        user=current_user,
        db=db,
        record_type=type,
        category=category,
        start_date=start_date,
        end_date=end_date,
        search=search,
        page=page,
        page_size=page_size,
    )


@router.get("/{record_id}", response_model=RecordResponse)
def get_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """

    """
    return record_service.get_record_by_id(record_id, current_user, db)


@router.put("/{record_id}", response_model=RecordResponse)
def update_record(
    record_id: int,
    data: RecordUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_analyst_or_above),
):
    """

    """
    return record_service.update_record(record_id, data, current_user, db)


@router.delete("/{record_id}")
def delete_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """

    """
    return record_service.delete_record(record_id, current_user, db)
