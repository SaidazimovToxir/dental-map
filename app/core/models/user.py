"""
User (Mijoz) model
"""
from sqlalchemy import Column, String, Integer, Float, DateTime, Enum, Text, BigInteger
from sqlalchemy.orm import relationship
from .base import BaseModel
import enum


class GenderEnum(enum.Enum):
    """Jins enum"""
    MALE = "male"
    FEMALE = "female"


class LanguageEnum(enum.Enum):
    """Til enum"""
    UZBEK = "uz"
    RUSSIAN = "ru"


class User(BaseModel):
    """Mijoz modeli"""
    
    __tablename__ = "users"
    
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
        index=True,
        comment="Telefon raqam"
    )
    
    age = Column(
        Integer, 
        nullable=True,
        comment="Yoshi"
    )
    
    gender = Column(
        Enum(GenderEnum, name='genderenum', values_callable=lambda obj: [e.value for e in obj]), 
        nullable=True,
        comment="Jinsi"
    )
    
    # Lokatsiya ma'lumotlari
    latitude = Column(
        Float, 
        nullable=True,
        comment="GPS kenglik"
    )
    
    longitude = Column(
        Float, 
        nullable=True,
        comment="GPS uzunlik"
    )
    
    region = Column(
        String(100), 
        nullable=True,
        comment="Viloyat"
    )
    
    district = Column(
        String(100), 
        nullable=True,
        comment="Tuman"
    )
    
    address = Column(
        Text, 
        nullable=True,
        comment="Manzil"
    )
    
    # Sozlamalar
    language = Column(
        Enum(LanguageEnum, name='languageenum', values_callable=lambda obj: [e.value for e in obj]), 
        default=None,
        nullable=True,
        comment="Interface tili"
    )
    
    # Bot foydalanish statistikasi
    last_activity = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Oxirgi faollik vaqti"
    )
    
    message_count = Column(
        Integer, 
        default=0,
        comment="Xabarlar soni"
    )
    
    # Relationships
    appointments = relationship(
        "Appointment", 
        back_populates="user", 
        cascade="all, delete-orphan"
    )
    
    reviews = relationship(
        "Review", 
        back_populates="user", 
        cascade="all, delete-orphan"
    )
    
    notifications = relationship(
        "Notification", 
        back_populates="user", 
        cascade="all, delete-orphan"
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
            return f"@{self.username}"
        return self.full_name
    
    def get_location_string(self):
        """Lokatsiya matnini olish"""
        parts = []
        if self.region:
            parts.append(self.region)
        if self.district:
            parts.append(self.district)
        
        return ", ".join(parts) if parts else "Lokatsiya kiritilmagan"
    
    def has_location(self):
        """GPS lokatsiya borligini tekshirish"""
        return self.latitude is not None and self.longitude is not None
    
    def __repr__(self):
        return f"<User(id={self.id}, telegram_id={self.telegram_id}, name='{self.full_name}')>"