from __future__ import annotations

from typing import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.config.settings import settings
from app.logger import get_logger

logger = get_logger("app.db")

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db() -> None:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        logger.info("Database connection established successfully")
    except Exception:
        logger.exception("Database connection failed")
        raise


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        logger.info("Database session opened")
        yield db
    except Exception:
        logger.exception("Database session error")
        raise
    finally:
        db.close()
        logger.info("Database session closed")
