"""
dependencies.py - FastAPI dependency functions for authentication and RBAC.
Inject these into route functions using Depends().

Note: Since we store role as a plain String in MySQL, we compare with .value
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User, UserRole

# Tells FastAPI to expect a Bearer token in Authorization header
bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    Extracts and validates JWT token from the request.
    Returns the logged-in User object.
    """
    token = credentials.credentials
    payload = decode_access_token(token)

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    user = db.query(User).filter(User.email == payload.get("sub")).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )
    return user


def require_role(*roles: UserRole):
    """
    Factory: returns a dependency that checks the user has one of the given roles.
    Compares string values since MySQL stores role as VARCHAR.
    Usage: Depends(require_role(UserRole.admin, UserRole.analyst))
    """
    role_values = [r.value for r in roles]

    def checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in role_values:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {role_values}",
            )
        return current_user
    return checker


# Shorthand dependency aliases
require_admin = require_role(UserRole.admin)
require_analyst_or_above = require_role(UserRole.admin, UserRole.analyst)
