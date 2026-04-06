"""
auth_service.py-Business logic for user registration and login.
MySQL note: role is stored as a plain string value.
"""
from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password, create_access_token
from app.models.user import User
from app.schemas.user import UserRegister, UserLogin, TokenResponse, UserResponse


def register_user(data: UserRegister, db: Session) -> UserResponse:
    """Register a new user. Raises 400 if email already exists."""
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    try:
        hashed_password = hash_password(data.password)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password is invalid or too long for hashing.",
        ) from exc

    user = User(
        name=data.name,
        email=data.email,
        hashed_password=hashed_password,
        role=data.role.value,   # Store as a plain string in Mysql
    )
    try:
        db.add(user)
        db.commit()
        db.refresh(user)
        if user.created_at is None:
            user.created_at = datetime.utcnow()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not create user. Email may already exist.",
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while creating user.",
        ) from exc
    return user


def login_user(data: UserLogin, db: Session) -> TokenResponse:
    """ """
    user = db.query(User).filter(User.email == data.email).first()

    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated",
        )

    if user.created_at is None:
        try:
            user.created_at = datetime.utcnow()
            db.commit()
            db.refresh(user)
        except SQLAlchemyError:
            db.rollback()
            user.created_at = datetime.utcnow()

    token = create_access_token({"sub": user.email, "role": user.role})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))
