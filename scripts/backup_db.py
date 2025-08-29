#!/usr/bin/env python3
"""
Database backup script
Creates backups of the PostgreSQL database
"""
import sys
import subprocess
import os
from datetime import datetime
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.config.settings import settings
from app.core.utils.logger import get_logger

logger = get_logger(__name__)


def create_backup_directory():
    """Create backup directory if it doesn't exist"""
    backup_dir = Path("backups")
    backup_dir.mkdir(exist_ok=True)
    return backup_dir


def create_database_backup():
    """Create PostgreSQL database backup"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = create_backup_directory()
        backup_file = backup_dir / f"dental_map_backup_{timestamp}.sql"
        
        # Extract database connection info
        db_settings = settings.database
        
        # Set environment variables for pg_dump
        env = os.environ.copy()
        env['PGPASSWORD'] = db_settings.password
        
        # pg_dump command
        cmd = [
            'pg_dump',
            '-h', db_settings.host,
            '-p', str(db_settings.port),
            '-U', db_settings.user,
            '-d', db_settings.name,
            '--verbose',
            '--no-owner',
            '--no-privileges',
            '--clean',
            '--if-exists',
            '-f', str(backup_file)
        ]
        
        print(f"Creating database backup...")
        print(f"Database: {db_settings.name}")
        print(f"Host: {db_settings.host}")
        print(f"Backup file: {backup_file}")
        
        # Execute pg_dump
        result = subprocess.run(cmd, env=env, capture_output=True, text=True)
        
        if result.returncode == 0:
            # Get file size
            file_size = backup_file.stat().st_size / (1024 * 1024)  # MB
            
            print(f"Backup created successfully!")
            print(f"File: {backup_file}")
            print(f"Size: {file_size:.2f} MB")
            
            logger.info(f"Database backup created: {backup_file}")
            return str(backup_file)
        else:
            print(f"Backup failed!")
            print(f"Error: {result.stderr}")
            logger.error(f"Backup failed: {result.stderr}")
            return None
            
    except Exception as e:
        print(f"Backup failed: {e}")
        logger.error(f"Backup failed: {e}")
        return None


def restore_database_backup(backup_file):
    """Restore database from backup"""
    try:
        backup_path = Path(backup_file)
        if not backup_path.exists():
            print(f"Backup file not found: {backup_file}")
            return False
        
        # Extract database connection info
        db_settings = settings.database
        
        # Set environment variables for psql
        env = os.environ.copy()
        env['PGPASSWORD'] = db_settings.password
        
        print(f"Restoring database from backup...")
        print(f"Backup file: {backup_path}")
        print(f"Database: {db_settings.name}")
        
        # Confirm restore
        confirm = input("This will replace all existing data! Continue? (y/N): ").strip().lower()
        if confirm != 'y':
            print("Restore cancelled")
            return False
        
        # psql command to restore
        cmd = [
            'psql',
            '-h', db_settings.host,
            '-p', str(db_settings.port),
            '-U', db_settings.user,
            '-d', db_settings.name,
            '-f', str(backup_path)
        ]
        
        # Execute restore
        result = subprocess.run(cmd, env=env, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("Database restored successfully!")
            logger.info(f"Database restored from: {backup_path}")
            return True
        else:
            print(f"Restore failed!")
            print(f"Error: {result.stderr}")
            logger.error(f"Restore failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"Restore failed: {e}")
        logger.error(f"Restore failed: {e}")
        return False


def list_backups():
    """List available backups"""
    backup_dir = Path("backups")
    
    if not backup_dir.exists():
        print("No backups directory found")
        return []
    
    backups = list(backup_dir.glob("dental_map_backup_*.sql"))
    
    if not backups:
        print("No backups found")
        return []
    
    print("Available backups:")
    print()
    
    backups.sort(key=lambda x: x.stat().st_mtime, reverse=True)
    
    for i, backup in enumerate(backups, 1):
        stat = backup.stat()
        size_mb = stat.st_size / (1024 * 1024)
        mod_time = datetime.fromtimestamp(stat.st_mtime)
        
        print(f"{i}. {backup.name}")
        print(f"   Size: {size_mb:.2f} MB")
        print(f"   Date: {mod_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print()
    
    return backups


def cleanup_old_backups(keep_days=30):
    """Remove backups older than specified days"""
    try:
        backup_dir = Path("backups")
        if not backup_dir.exists():
            return
        
        cutoff_time = datetime.now().timestamp() - (keep_days * 24 * 3600)
        removed_count = 0
        
        for backup_file in backup_dir.glob("dental_map_backup_*.sql"):
            if backup_file.stat().st_mtime < cutoff_time:
                backup_file.unlink()
                removed_count += 1
                logger.info(f"Removed old backup: {backup_file}")
        
        if removed_count > 0:
            print(f"Removed {removed_count} old backup(s)")
        else:
            print("No old backups to remove")
            
    except Exception as e:
        print(f"Cleanup failed: {e}")
        logger.error(f"Backup cleanup failed: {e}")


def main():
    """Main function"""
    print("Database Backup Tool")
    
    while True:
        print()
        print("Select action:")
        print("1. Create backup")
        print("2. List backups")  
        print("3. Restore from backup")
        print("4. Cleanup old backups")
        print("5. Exit")
        print()
        
        choice = input("Enter choice (1-5): ").strip()
        print()
        
        if choice == "1":
            create_database_backup()
            
        elif choice == "2":
            list_backups()
            
        elif choice == "3":
            backups = list_backups()
            if backups:
                try:
                    selection = int(input("Select backup number to restore: ")) - 1
                    if 0 <= selection < len(backups):
                        restore_database_backup(backups[selection])
                    else:
                        print("Invalid selection")
                except ValueError:
                    print("Invalid number")
                    
        elif choice == "4":
            days = input("Keep backups for how many days? (default: 30): ").strip()
            if days.isdigit():
                cleanup_old_backups(int(days))
            else:
                cleanup_old_backups()
                
        elif choice == "5":
            print("Goodbye!")
            break
            
        else:
            print("Invalid choice")


if __name__ == "__main__":
    main()