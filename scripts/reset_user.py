#!/usr/bin/env python3
"""
Reset user data script for testing
"""
import sys
import os
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.config.database import get_db_session
from app.core.services.user_service import UserService
from app.infrastructure.cache.cache_service import cache_service

def reset_user_data(telegram_id: int):
    """Reset user data for testing"""
    try:
        with get_db_session() as db:
            user_service = UserService(db)
            
            # Get user
            user = user_service.get_by_telegram_id(telegram_id)
            if not user:
                print(f"User with telegram_id {telegram_id} not found")
                return False
            
            print(f"Found user: {user.first_name} (ID: {user.id})")
            print("Current user data:")
            print(f"  Language: {user.language}")
            print(f"  Phone: {user.phone_number}")
            print(f"  Location: {user.latitude}, {user.longitude}")
            print(f"  Region: {user.region}")
            print(f"  District: {user.district}")
            
            # Reset user data
            reset_data = {
                "language": None,
                "phone_number": None,
                "latitude": None,
                "longitude": None,
                "region": None,
                "district": None,
                "address": None
            }
            
            updated_user = user_service.update_profile(telegram_id, reset_data)
            if updated_user:
                print("✅ User data reset successfully")
                
                # Clear cache
                cache_service.clear_user_state(telegram_id)
                cache_service.clear_user_data(telegram_id)
                print("✅ Cache cleared")
                
                return True
            else:
                print("❌ Failed to reset user data")
                return False
                
    except Exception as e:
        print(f"❌ Error resetting user data: {e}")
        return False

def reset_all_users():
    """Reset all users data for testing"""
    try:
        with get_db_session() as db:
            user_service = UserService(db)
            
            # Get all users
            users = user_service.get_all()
            print(f"Found {len(users)} users")
            
            for user in users:
                print(f"\nResetting user: {user.first_name} (ID: {user.id})")
                reset_user_data(user.telegram_id)
                
    except Exception as e:
        print(f"❌ Error resetting all users: {e}")

def main():
    """Main function"""
    print("🔄 User Data Reset Script")
    print("=" * 40)
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python reset_user.py <telegram_id>  # Reset specific user")
        print("  python reset_user.py --all          # Reset all users")
        return
    
    if sys.argv[1] == "--all":
        print("⚠️  This will reset ALL users. Are you sure? (y/N): ", end="")
        confirm = input().strip().lower()
        if confirm == 'y':
            reset_all_users()
        else:
            print("Operation cancelled")
    else:
        try:
            telegram_id = int(sys.argv[1])
            reset_user_data(telegram_id)
        except ValueError:
            print("❌ Invalid telegram_id. Must be a number.")
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
