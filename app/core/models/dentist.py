"""
Dentist (Stomatolog) model
"""
from sqlalchemy import Column, String, Integer, Float, Boolean, Text, DateTime, Enum, JSON, BigInteger
from sqlalchemy.orm import relationship
from .base import BaseModel
import enum
from datetime import datetime


class DentistTypeEnum(enum.Enum):
    """Stomatolog turi"""
    ALL = "all"  # Barcha turlar
    MEN = "men"  # Erkaklar stomatologi
    WOMEN = "women"  # Ayollar stomatologi
    CHILDREN = "children"  # Bolalar stomatologi


class DentistStatusEnum(enum.Enum):
    """Stomatolog holati"""
    PENDING = "pending"  # Kutilmoqda
    APPROVED = "approved"  # Tasdiqlangan
    REJECTED = "rejected"  # Rad etilgan
    SUSPENDED = "suspended"  # To'xtatilgan
    INACTIVE = "inactive"  # Nofaol (to'lov qilmagan)


class WorkingHoursEnum(enum.Enum):
    """Ish vaqti turi"""
    REGULAR = "regular"  # Oddiy (kun davomida)
    FULL_TIME = "24_7"  # 24/7


class Dentist(BaseModel):
    """Stomatolog modeli"""
    
    __tablename__ = "dentists"
    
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
        nullable=False,
        comment="Familiya"
    )
    
    phone_number = Column(
        String(20), 
        nullable=False,
        index=True,
        comment="Telefon raqam"
    )
    
    # Professional ma'lumotlar
    specialization = Column(
        Enum(DentistTypeEnum), 
        default=DentistTypeEnum.ALL,
        nullable=False,
        comment="Mutaxassisligi"
    )
    
    experience_years = Column(
        Integer, 
        nullable=False,
        comment="Tajriba (yil)"
    )
    
    license_number = Column(
        String(100), 
        nullable=True,
        comment="Litsenziya raqami"
    )
    
    # Klinika ma'lumotlari
    clinic_name = Column(
        String(200), 
        nullable=False,
        comment="Klinika nomi"
    )
    
    clinic_address = Column(
        Text, 
        nullable=False,
        comment="Klinika manzili"
    )
    
    # Lokatsiya
    latitude = Column(
        Float, 
        nullable=False,
        comment="GPS kenglik"
    )
    
    longitude = Column(
        Float, 
        nullable=False,
        comment="GPS uzunlik"
    )
    
    region = Column(
        String(100), 
        nullable=False,
        comment="Viloyat"
    )
    
    district = Column(
        String(100), 
        nullable=False,
        comment="Tuman"
    )
    
    # Ish vaqti
    working_hours_type = Column(
        Enum(WorkingHoursEnum), 
        default=WorkingHoursEnum.REGULAR,
        nullable=False,
        comment="Ish vaqti turi"
    )
    
    working_schedule = Column(
        JSON, 
        nullable=True,
        comment="Haftalik ish jadvali JSON formatda"
    )
    
    # Xizmatlar va narxlar
    services = Column(
        JSON, 
        nullable=True,
        comment="Ko'rsatiladigan xizmatlar ro'yxati"
    )
    
    pricing = Column(
        JSON, 
        nullable=True,
        comment="Xizmat narxlari"
    )
    
    # Profil ma'lumotlari
    bio = Column(
        Text, 
        nullable=True,
        comment="Qisqa tavsif"
    )
    
    profile_photo = Column(
        String(500), 
        nullable=True,
        comment="Profil rasmi yo'li"
    )
    
    # Status va holat
    status = Column(
        Enum(DentistStatusEnum), 
        default=DentistStatusEnum.PENDING,
        nullable=False,
        comment="Stomatolog holati"
    )
    
    is_verified = Column(
        Boolean, 
        default=False,
        comment="Tasdiqlangan"
    )
    
    is_premium = Column(
        Boolean, 
        default=False,
        comment="Premium obuna"
    )
    
    # To'lov ma'lumotlari
    subscription_end_date = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Obuna tugash sanasi"
    )
    
    last_payment_date = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Oxirgi to'lov sanasi"
    )
    
    # Statistika
    rating = Column(
        Float, 
        default=0.0,
        comment="O'rtacha reyting"
    )
    
    review_count = Column(
        Integer, 
        default=0,
        comment="Sharhlar soni"
    )
    
    appointment_count = Column(
        Integer, 
        default=0,
        comment="Umumiy qabullar soni"
    )
    
    view_count = Column(
        Integer, 
        default=0,
        comment="Profil ko'rilgan soni"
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
    
    # Admin ma'lumotlari
    approved_by = Column(
        Integer, 
        nullable=True,
        comment="Kim tomonidan tasdiqlangan (admin_id)"
    )
    
    approved_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Tasdiqlanган vaqt"
    )
    
    rejection_reason = Column(
        Text, 
        nullable=True,
        comment="Rad etish sababi"
    )
    
    # Relationships
    appointments = relationship(
        "Appointment", 
        back_populates="dentist", 
        cascade="all, delete-orphan"
    )
    
    reviews = relationship(
        "Review", 
        back_populates="dentist", 
        cascade="all, delete-orphan"
    )
    
    payments = relationship(
        "Payment", 
        back_populates="dentist", 
        cascade="all, delete-orphan"
    )
    
    notifications = relationship(
        "Notification", 
        back_populates="dentist", 
        cascade="all, delete-orphan"
    )
    
    @property
    def full_name(self):
        """To'liq ism"""
        return f"{self.first_name} {self.last_name}"
    
    @property
    def display_name(self):
        """Ko'rsatish uchun ism"""
        if self.username:
            return f"Dr. {self.full_name} (@{self.username})"
        return f"Dr. {self.full_name}"
    
    @property
    def is_subscription_active(self):
        """Obuna faolligini tekshirish"""
        if not self.subscription_end_date:
            return False
        return self.subscription_end_date > datetime.utcnow()
    
    @property
    def is_available(self):
        """Mijozlar uchun mavjudligini tekshirish"""
        return (
            self.status == DentistStatusEnum.APPROVED and
            self.is_active and
            self.is_subscription_active
        )
    
    def get_specialization_display(self):
        """Mutaxassislik nomini olish"""
        specializations = {
            DentistTypeEnum.ALL: "Umumiy stomatolog",
            DentistTypeEnum.MEN: "Erkaklar stomatologi",
            DentistTypeEnum.WOMEN: "Ayollar stomatologi",
            DentistTypeEnum.CHILDREN: "Bolalar stomatologi"
        }
        return specializations.get(self.specialization, "Noma'lum")
    
    def get_location_string(self):
        """Lokatsiya matnini olish"""
        return f"{self.region}, {self.district}"
    
    def get_working_hours_display(self):
        """Ish vaqti matnini olish"""
        if self.working_hours_type == WorkingHoursEnum.FULL_TIME:
            return "24/7"
        return "Ish vaqti bo'yicha"
    
    def update_rating(self, new_rating: float):
        """Reytingni yangilash"""
        if self.review_count == 0:
            self.rating = new_rating
            self.review_count = 1
        else:
            total_rating = self.rating * self.review_count
            self.review_count += 1
            self.rating = (total_rating + new_rating) / self.review_count
    
    def __repr__(self):
        return f"<Dentist(id={self.id}, telegram_id={self.telegram_id}, name='Dr. {self.full_name}')>"