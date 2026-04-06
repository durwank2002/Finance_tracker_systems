"""
user.py-SQLAlchemy model for the 'users' table.
MySQL note: all String columns must have an explicit length.
Enum is stored as VARCHAR for better MySQL compatibility.
"""
import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base


class UserRole(str, enum.Enum):
    admin = "admin"        # Can do everything including delete any record
    analyst = "analyst"    # Can create and edit records, see analytics
    viewer = "viewer"      # Read-only access


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    
    role = Column(String(20), default=UserRole.viewer.value, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, server_default=func.now(), nullable=False)


    records = relationship("FinancialRecord", back_populates="owner", cascade="all, delete")
