"""
record.py - SQLAlchemy model for the 'financial_records' table.
MySQL note: String columns need explicit lengths. DateTime used instead of
DateTime(timezone=True) since MySQL's DATETIME doesn't store timezone info.
"""
import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Date, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base


class RecordType(str, enum.Enum):
    income = "income"
    expense = "expense"


class FinancialRecord(Base):
    __tablename__ = "financial_records"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    # Store type as String - avoids MySQL ENUM migration headaches
    type = Column(String(10), nullable=False)       # "income" or "expense"
    category = Column(String(100), nullable=False)  # e.g. "salary", "food", "rent"
    date = Column(Date, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=func.now(), nullable=True)

    # Many record --> one user
    owner = relationship("User", back_populates="records")
