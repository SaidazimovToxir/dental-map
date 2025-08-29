"""
Database konfiguratsiya va ulanish
"""
from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from contextlib import contextmanager
import logging

from app.config.settings import settings

logger = logging.getLogger(__name__)

# Database engine yaratish
engine = create_engine(
    settings.database.url,
    poolclass=QueuePool,
    pool_size=settings.database.pool_size,
    max_overflow=settings.database.max_overflow,
    pool_timeout=settings.database.pool_timeout,
    pool_pre_ping=True,  # Connection health check
    echo=settings.debug,  # SQL query logging in debug mode
)

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base model class
Base = declarative_base()


# Database session dependency
def get_db() -> Session:
    """Database session yaratish"""
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database session error: {e}")
        db.rollback()
        raise
    finally:
        db.close()


@contextmanager
def get_db_session():
    """Context manager bilan database session"""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception as e:
        logger.error(f"Database session error: {e}")
        db.rollback()
        raise
    finally:
        db.close()


# Database events
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    """SQLite uchun pragmalar (agar kerak bo'lsa)"""
    pass


@event.listens_for(engine, "connect")
def receive_connect(dbapi_connection, connection_record):
    """Connection event handler"""
    logger.info("Database connected successfully")


@event.listens_for(engine, "disconnect")
def receive_disconnect(dbapi_connection, connection_record):
    """Disconnect event handler"""
    logger.info("Database disconnected")


def init_database():
    """Database va jadvallarni yaratish"""
    try:
        # Barcha modellarni import qilish
        from app.core.models import (
            user, dentist, appointment, review, 
            admin, payment, notification, location
        )
        
        # Jadvallarni yaratish
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
        
        return True
    except Exception as e:
        logger.error(f"Database initialization error: {e}")
        return False


def check_database_connection():
    """Database ulanishini tekshirish"""
    try:
        with engine.connect() as connection:
            connection.execute("SELECT 1")
        logger.info("Database connection is healthy")
        return True
    except Exception as e:
        logger.error(f"Database connection error: {e}")
        return False


def drop_all_tables():
    """Barcha jadvallarni o'chirish (faqat development da)"""
    if not settings.debug:
        raise RuntimeError("This operation is only allowed in debug mode")
    
    try:
        Base.metadata.drop_all(bind=engine)
        logger.warning("All database tables dropped")
        return True
    except Exception as e:
        logger.error(f"Error dropping tables: {e}")
        return False