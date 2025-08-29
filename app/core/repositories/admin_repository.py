from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from .base_repository import BaseRepository
from app.core.models.admin import Admin, AdminRoleEnum

class AdminRepository(BaseRepository[Admin]):
    def __init__(self, db: Session):
        super().__init__(db, Admin)

    def get_by_telegram_id(self, telegram_id: int) -> Optional[Admin]:
        return self.db.query(Admin).filter(
            and_(Admin.telegram_id == telegram_id, Admin.is_deleted == False)
        ).first()

    def get_super_admins(self) -> List[Admin]:
        return self.db.query(Admin).filter(
            and_(
                Admin.is_super_admin == True,
                Admin.is_active == True,
                Admin.is_deleted == False
            )
        ).all()

    def get_moderators(self) -> List[Admin]:
        return self.db.query(Admin).filter(
            and_(
                Admin.role == AdminRoleEnum.MODERATOR,
                Admin.is_active == True,
                Admin.is_deleted == False
            )
        ).all()

    def get_active_admins(self) -> List[Admin]:
        return self.db.query(Admin).filter(
            and_(
                Admin.is_active == True,
                Admin.is_deleted == False
            )
        ).order_by(desc(Admin.last_activity)).all()

    def is_admin(self, telegram_id: int) -> bool:
        admin = self.get_by_telegram_id(telegram_id)
        return admin is not None and admin.is_active

    def is_super_admin(self, telegram_id: int) -> bool:
        admin = self.get_by_telegram_id(telegram_id)
        return admin is not None and admin.is_super_admin and admin.is_active

    def has_permission(self, telegram_id: int, permission: str) -> bool:
        admin = self.get_by_telegram_id(telegram_id)
        if not admin or not admin.is_active:
            return False
        return admin.has_permission(permission)

    def update_last_activity(self, telegram_id: int):
        admin = self.get_by_telegram_id(telegram_id)
        if admin:
            admin.update_last_activity()
            self.db.commit()

    def login_admin(self, telegram_id: int):
        admin = self.get_by_telegram_id(telegram_id)
        if admin:
            admin.login()
            self.db.commit()

    def get_admin_stats(self) -> dict:
        total_admins = self.db.query(Admin).filter(Admin.is_deleted == False).count()
        active_admins = self.db.query(Admin).filter(
            and_(Admin.is_active == True, Admin.is_deleted == False)
        ).count()
        super_admins = self.db.query(Admin).filter(
            and_(Admin.is_super_admin == True, Admin.is_deleted == False)
        ).count()
        moderators = self.db.query(Admin).filter(
            and_(
                Admin.role == AdminRoleEnum.MODERATOR,
                Admin.is_deleted == False
            )
        ).count()

        return {
            "total_admins": total_admins,
            "active_admins": active_admins,
            "super_admins": super_admins,
            "moderators": moderators
        }