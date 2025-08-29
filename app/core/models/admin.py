"""
Admin model
"""
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, BigInteger
from sqlalchemy.orm import relationship
from .base import BaseModel
from datetime import datetime
import enum
from sqlalchemy import Enum


class AdminRoleEnum(enum.Enum):
    """Admin rollari"""
    SUPER_ADMIN = "super_admin"  # Super admin
    MODERATOR = "moderator"  # Moderator


class Admin(BaseModel):
    """Admin modeli"""
    
    __tablename__ = "admins"
    
    # Telegram ma'lumotlari
    telegram_id = Column(
        BigInteger, 
        unique=True, 
        nullable=False, 
        index=True,
        comment="Telegram user ID"
    )
    
    username = Column(
        String(100), 
        nullable=True,
        comment="Telegram username"
    )
    
    # Shaxsiy ma'lumotlar
    first_name = Column(
        String(100), 
        nullable=False,
        comment="Ism"
    )
    
    last_name = Column(
        String(100), 
        nullable=True,
        comment="Familiya"
    )
    
    phone_number = Column(
        String(20), 
        nullable=True,
        comment="Telefon raqam"
    )
    
    # Admin role va huquqlar
    role = Column(
        Enum(AdminRoleEnum), 
        default=AdminRoleEnum.MODERATOR,
        nullable=False,
        comment="Admin roli"
    )
    
    # Huquqlar (JSON formatda)
    permissions = Column(
        JSON, 
        nullable=True,
        comment="Admin huquqlari ro'yxati"
    )
    
    # Status
    is_super_admin = Column(
        Boolean, 
        default=False,
        comment="Super admin"
    )
    
    can_manage_users = Column(
        Boolean, 
        default=True,
        comment="Foydalanuvchilarni boshqarish huquqi"
    )
    
    can_manage_dentists = Column(
        Boolean, 
        default=True,
        comment="Stomatologlarni boshqarish huquqi"
    )
    
    can_manage_appointments = Column(
        Boolean, 
        default=True,
        comment="Qabullarni boshqarish huquqi"
    )
    
    can_manage_payments = Column(
        Boolean, 
        default=False,
        comment="To'lovlarni boshqarish huquqi"
    )
    
    can_view_statistics = Column(
        Boolean, 
        default=True,
        comment="Statistikalarni ko'rish huquqi"
    )
    
    can_export_data = Column(
        Boolean, 
        default=False,
        comment="Ma'lumotlarni eksport qilish huquqi"
    )
    
    can_send_broadcasts = Column(
        Boolean, 
        default=False,
        comment="Ommaviy xabar yuborish huquqi"
    )
    
    can_moderate_reviews = Column(
        Boolean, 
        default=True,
        comment="Sharhlarni moderatsiya qilish huquqi"
    )
    
    # Aktivlik ma'lumotlari
    last_login = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Oxirgi kirish vaqti"
    )
    
    last_activity = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Oxirgi faollik vaqti"
    )
    
    login_count = Column(
        Integer, 
        default=0,
        comment="Kirish soni"
    )
    
    # Yaratuvchi ma'lumotlari
    created_by = Column(
        Integer, 
        nullable=True,
        comment="Kim tomonidan yaratilgan (admin_id)"
    )
    
    # Sozlamalar
    language = Column(
        String(10), 
        default="uz",
        comment="Interface tili"
    )
    
    notification_enabled = Column(
        Boolean, 
        default=True,
        comment="Bildirishnomalar yoqilgan"
    )
    
    # Bio va notes
    bio = Column(
        Text, 
        nullable=True,
        comment="Qisqa tavsif"
    )
    
    notes = Column(
        Text, 
        nullable=True,
        comment="Qo'shimcha eslatmalar"
    )
    
    @property
    def full_name(self):
        """To'liq ism"""
        if self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.first_name
    
    @property
    def display_name(self):
        """Ko'rsatish uchun ism"""
        if self.username:
            return f"{self.full_name} (@{self.username})"
        return self.full_name
    
    def get_role_display(self):
        """Role nomini olish"""
        roles = {
            AdminRoleEnum.SUPER_ADMIN: "Super Admin",
            AdminRoleEnum.MODERATOR: "Moderator"
        }
        return roles.get(self.role, "Noma'lum")
    
    def has_permission(self, permission: str):
        """Muayyan huquq borligini tekshirish"""
        if self.is_super_admin:
            return True
        
        # Huquqlarni tekshirish
        permission_mapping = {
            "manage_users": self.can_manage_users,
            "manage_dentists": self.can_manage_dentists,
            "manage_appointments": self.can_manage_appointments,
            "manage_payments": self.can_manage_payments,
            "view_statistics": self.can_view_statistics,
            "export_data": self.can_export_data,
            "send_broadcasts": self.can_send_broadcasts,
            "moderate_reviews": self.can_moderate_reviews,
        }
        
        return permission_mapping.get(permission, False)
    
    def update_last_activity(self):
        """Oxirgi faollik vaqtini yangilash"""
        self.last_activity = datetime.utcnow()
    
    def login(self):
        """Login qilish"""
        self.last_login = datetime.utcnow()
        self.login_count += 1
        self.update_last_activity()
    
    def grant_permission(self, permission: str):
        """Huquq berish"""
        if hasattr(self, f"can_{permission}"):
            setattr(self, f"can_{permission}", True)
    
    def revoke_permission(self, permission: str):
        """Huquqni olib tashlash"""
        if hasattr(self, f"can_{permission}"):
            setattr(self, f"can_{permission}", False)
    
    def make_super_admin(self):
        """Super admin qilish"""
        self.is_super_admin = True
        self.role = AdminRoleEnum.SUPER_ADMIN
        # Barcha huquqlarni berish
        self.can_manage_users = True
        self.can_manage_dentists = True
        self.can_manage_appointments = True
        self.can_manage_payments = True
        self.can_view_statistics = True
        self.can_export_data = True
        self.can_send_broadcasts = True
        self.can_moderate_reviews = True
    
    def __repr__(self):
        return f"<Admin(id={self.id}, telegram_id={self.telegram_id}, role={self.role.value})>"