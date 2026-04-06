"""
session.py - Sets up the SQLAlchemy engine and session for MySQL.
get_db() is a FastAPI dependency that provides a DB session per request.
MySQL needs pool_pre_ping=True to handle dropped connections gracefully.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.core.config import settings

# pool_pre_ping
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,       # Reconnect automatically if connection was dropped
    pool_recycle=3600,        # Recycle connections every 1 hour (MySQL's wait_timeout default is 8h)
)


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


Base = declarative_base()


def get_db():
    """

    """
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
