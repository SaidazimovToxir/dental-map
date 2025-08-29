#!/usr/bin/env python3
"""
Database initialization script
Creates tables and populates initial data
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.config.database import engine, Base
from app.core.models import *
from app.config.settings import settings
from app.core.utils.logger import get_logger

logger = get_logger(__name__)


def create_tables():
    """Create all database tables"""
    try:
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
        return True
    except Exception as e:
        logger.error(f"Failed to create tables: {e}")
        return False


def populate_initial_data():
    """Populate database with initial data"""
    try:
        from app.config.database import get_db_session
        
        logger.info("Populating initial data...")
        
        with get_db_session() as db:
            # Check if data already exists
            from app.core.services import AdminService
            admin_service = AdminService(db)
            
            if admin_service.count() > 0:
                logger.info("Initial data already exists, skipping...")
                return True
            
            # Create super admin
            admin_service.create_super_admin(
                telegram_id=settings.telegram.super_admin_id,
                first_name="Super",
                last_name="Admin",
                phone_number=None
            )
            logger.info(f"Super admin created with Telegram ID: {settings.telegram.super_admin_id}")
        
        logger.info("Initial data populated successfully")
        return True
        
    except Exception as e:
        logger.error(f"Failed to populate initial data: {e}")
        return False


def check_database_connection():
    """Check database connection"""
    try:
        from app.config.database import get_db_session
        from sqlalchemy import text
        
        logger.info("Checking database connection...")
        
        with get_db_session() as db:
            # Simple query to test connection
            result = db.execute(text("SELECT 1")).fetchone()
            if result:
                logger.info("Database connection successful")
                return True
            
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return False


def main():
    """Main initialization function"""
    print("🗄️ Initializing Dental Map Database...")
    
    # Check database connection
    if not check_database_connection():
        print("❌ Database connection failed!")
        sys.exit(1)
    
    # Create tables
    if not create_tables():
        print("❌ Failed to create tables!")
        sys.exit(1)
    
    # Populate initial data
    if not populate_initial_data():
        print("❌ Failed to populate initial data!")
        sys.exit(1)
    
    print("✅ Database initialization completed successfully!")
    print(f"📋 Super Admin Telegram ID: {settings.telegram.super_admin_id}")
    print("🚀 You can now start the bot!")


if __name__ == "__main__":
    main()