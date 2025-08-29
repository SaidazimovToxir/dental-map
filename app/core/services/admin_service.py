from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from .base_service import BaseService
from app.core.repositories.admin_repository import AdminRepository
from app.core.models.admin import Admin, AdminRoleEnum

class AdminService(BaseService[Admin]):
    def __init__(self, db: Session):
        self.repository = AdminRepository(db)
        super().__init__(db, self.repository)

    def create_admin(self, telegram_id: int, first_name: str, role: AdminRoleEnum = AdminRoleEnum.MODERATOR,
                    created_by: int = None, last_name: str = None, phone_number: str = None) -> Admin:
        admin_data = {
            "telegram_id": telegram_id,
            "first_name": first_name,
            "last_name": last_name,
            "phone_number": phone_number,
            "role": role,
            "created_by": created_by,
            "is_super_admin": role == AdminRoleEnum.SUPER_ADMIN
        }
        return self.repository.create(admin_data)

    def get_by_telegram_id(self, telegram_id: int) -> Optional[Admin]:
        return self.repository.get_by_telegram_id(telegram_id)

    def is_admin(self, telegram_id: int) -> bool:
        return self.repository.is_admin(telegram_id)

    def is_super_admin(self, telegram_id: int) -> bool:
        return self.repository.is_super_admin(telegram_id)

    def has_permission(self, telegram_id: int, permission: str) -> bool:
        return self.repository.has_permission(telegram_id, permission)

    def get_super_admins(self) -> List[Admin]:
        return self.repository.get_super_admins()

    def get_moderators(self) -> List[Admin]:
        return self.repository.get_moderators()

    def get_active_admins(self) -> List[Admin]:
        return self.repository.get_active_admins()

    def login_admin(self, telegram_id: int) -> Optional[Admin]:
        admin = self.get_by_telegram_id(telegram_id)
        if admin:
            self.repository.login_admin(telegram_id)
            return admin
        return None

    def update_last_activity(self, telegram_id: int):
        return self.repository.update_last_activity(telegram_id)

    def promote_to_super_admin(self, admin_id: int) -> Optional[Admin]:
        admin = self.get_by_id(admin_id)
        if admin:
            admin.make_super_admin()
            self.db.commit()
            return admin
        return None

    def grant_permission(self, admin_id: int, permission: str) -> Optional[Admin]:
        admin = self.get_by_id(admin_id)
        if admin:
            admin.grant_permission(permission)
            self.db.commit()
            return admin
        return None

    def revoke_permission(self, admin_id: int, permission: str) -> Optional[Admin]:
        admin = self.get_by_id(admin_id)
        if admin:
            admin.revoke_permission(permission)
            self.db.commit()
            return admin
        return None

    def deactivate_admin(self, admin_id: int) -> Optional[Admin]:
        update_data = {"is_active": False}
        return self.repository.update(admin_id, update_data)

    def activate_admin(self, admin_id: int) -> Optional[Admin]:
        update_data = {"is_active": True}
        return self.repository.update(admin_id, update_data)

    def update_admin_profile(self, telegram_id: int, profile_data: Dict[str, Any]) -> Optional[Admin]:
        admin = self.get_by_telegram_id(telegram_id)
        if admin:
            return self.repository.update(admin.id, profile_data)
        return None

    def get_admin_statistics(self) -> Dict[str, int]:
        return self.repository.get_admin_stats()

    def create_super_admin(self, telegram_id: int, first_name: str, 
                          last_name: str = None, phone_number: str = None) -> Admin:
        admin_data = {
            "telegram_id": telegram_id,
            "first_name": first_name,
            "last_name": last_name,
            "phone_number": phone_number,
            "role": AdminRoleEnum.SUPER_ADMIN,
            "is_super_admin": True,
            "can_manage_users": True,
            "can_manage_dentists": True,
            "can_manage_appointments": True,
            "can_manage_payments": True,
            "can_view_statistics": True,
            "can_export_data": True,
            "can_send_broadcasts": True,
            "can_moderate_reviews": True
        }
        return self.repository.create(admin_data)

    def change_admin_role(self, admin_id: int, new_role: AdminRoleEnum) -> Optional[Admin]:
        admin = self.get_by_id(admin_id)
        if admin:
            update_data = {
                "role": new_role,
                "is_super_admin": new_role == AdminRoleEnum.SUPER_ADMIN
            }
            
            # Set permissions based on role
            if new_role == AdminRoleEnum.SUPER_ADMIN:
                update_data.update({
                    "can_manage_users": True,
                    "can_manage_dentists": True,
                    "can_manage_appointments": True,
                    "can_manage_payments": True,
                    "can_view_statistics": True,
                    "can_export_data": True,
                    "can_send_broadcasts": True,
                    "can_moderate_reviews": True
                })
            else:  # MODERATOR
                update_data.update({
                    "can_manage_payments": False,
                    "can_export_data": False,
                    "can_send_broadcasts": False
                })
            
            return self.repository.update(admin_id, update_data)
        return None

    def get_admin_activity_log(self, days: int = 30) -> List[Admin]:
        from datetime import datetime, timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        return self.db.query(Admin).filter(
            Admin.last_activity >= cutoff_date,
            Admin.is_deleted == False
        ).order_by(Admin.last_activity.desc()).all()