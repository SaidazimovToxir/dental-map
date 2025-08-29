#!/usr/bin/env python3
"""
Create admin script
Creates new admin users for the system
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.config.database import get_db_session
from app.core.services import AdminService
from app.core.utils.logger import get_logger

logger = get_logger(__name__)


def get_admin_input():
    """Get admin information from user input"""
    print("🔐 Creating new admin user...")
    print()
    
    telegram_id = input("Telegram ID: ").strip()
    if not telegram_id.isdigit():
        print("❌ Telegram ID must be a number!")
        return None
    
    telegram_username = input("Telegram Username (optional): ").strip()
    if telegram_username and not telegram_username.startswith('@'):
        telegram_username = f"@{telegram_username}"
    
    print("\nRole options:")
    print("1. admin - Basic admin permissions")
    print("2. super_admin - Full system access")
    
    role_choice = input("Select role (1-2): ").strip()
    if role_choice == "1":
        role = "admin"
        permissions = [
            'manage_users', 'manage_dentists', 'manage_appointments',
            'view_statistics'
        ]
    elif role_choice == "2":
        role = "super_admin"
        permissions = [
            'manage_users', 'manage_dentists', 'manage_appointments',
            'view_statistics', 'export_data', 'broadcast', 'manage_payments',
            'manage_admins', 'system_settings'
        ]
    else:
        print("❌ Invalid role selection!")
        return None
    
    print("\nPermissions to be granted:")
    for perm in permissions:
        print(f"  - {perm}")
    
    confirm = input("\nCreate admin? (y/N): ").strip().lower()
    if confirm != 'y':
        print("❌ Admin creation cancelled")
        return None
    
    return {
        'telegram_id': int(telegram_id),
        'telegram_username': telegram_username or None,
        'role': role,
        'permissions': permissions,
        'is_active': True
    }


def create_admin(admin_data):
    """Create admin in database"""
    try:
        with get_db_session() as db:
            admin_service = AdminService(db)
            
            # Check if admin already exists
            existing_admin = admin_service.get_by_telegram_id(admin_data['telegram_id'])
            if existing_admin:
                print(f"❌ Admin with Telegram ID {admin_data['telegram_id']} already exists!")
                return False
            
            # Create admin
            admin = admin_service.create_admin(admin_data)
            
            print("✅ Admin created successfully!")
            print(f"📋 Details:")
            print(f"   Telegram ID: {admin.telegram_id}")
            print(f"   Username: {admin.telegram_username or 'Not provided'}")
            print(f"   Role: {admin.role}")
            print(f"   Permissions: {', '.join(admin.permissions)}")
            
            return True
            
    except Exception as e:
        logger.error(f"Failed to create admin: {e}")
        print(f"❌ Failed to create admin: {e}")
        return False


def list_admins():
    """List all existing admins"""
    try:
        with get_db_session() as db:
            admin_service = AdminService(db)
            admins = admin_service.get_all_admins()
            
            if not admins:
                print("📋 No admins found")
                return
            
            print("📋 Existing admins:")
            print()
            
            for admin in admins:
                status = "🟢 Active" if admin.is_active else "🔴 Inactive"
                print(f"ID: {admin.telegram_id}")
                print(f"Username: {admin.telegram_username or 'N/A'}")
                print(f"Role: {admin.role}")
                print(f"Status: {status}")
                print(f"Created: {admin.created_at.strftime('%Y-%m-%d %H:%M')}")
                print("-" * 40)
            
    except Exception as e:
        logger.error(f"Failed to list admins: {e}")
        print(f"❌ Failed to list admins: {e}")


def deactivate_admin():
    """Deactivate an existing admin"""
    telegram_id = input("Enter Telegram ID to deactivate: ").strip()
    if not telegram_id.isdigit():
        print("❌ Invalid Telegram ID!")
        return
    
    try:
        with get_db_session() as db:
            admin_service = AdminService(db)
            
            admin = admin_service.get_by_telegram_id(int(telegram_id))
            if not admin:
                print("❌ Admin not found!")
                return
            
            if not admin.is_active:
                print("❌ Admin is already inactive!")
                return
            
            print(f"Admin to deactivate:")
            print(f"  ID: {admin.telegram_id}")
            print(f"  Username: {admin.telegram_username or 'N/A'}")
            print(f"  Role: {admin.role}")
            
            confirm = input("\nDeactivate this admin? (y/N): ").strip().lower()
            if confirm != 'y':
                print("❌ Deactivation cancelled")
                return
            
            admin_service.deactivate_admin(admin.telegram_id)
            print("✅ Admin deactivated successfully!")
            
    except Exception as e:
        logger.error(f"Failed to deactivate admin: {e}")
        print(f"❌ Failed to deactivate admin: {e}")


def main():
    """Main function"""
    print("👨‍💼 Dental Map Admin Management")
    print()
    
    while True:
        print("Select action:")
        print("1. Create new admin")
        print("2. List existing admins")
        print("3. Deactivate admin")
        print("4. Exit")
        print()
        
        choice = input("Enter choice (1-4): ").strip()
        print()
        
        if choice == "1":
            admin_data = get_admin_input()
            if admin_data:
                create_admin(admin_data)
        
        elif choice == "2":
            list_admins()
        
        elif choice == "3":
            deactivate_admin()
        
        elif choice == "4":
            print("👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice!")
        
        print()


if __name__ == "__main__":
    main()