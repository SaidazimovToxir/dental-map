"""
Appointment (Qabul) model
"""
from sqlalchemy import Column, String, Integer, Float, DateTime, Enum, Text, ForeignKey
from sqlalchemy.orm import relationship
from .base import BaseModel
import enum
from datetime import datetime


class AppointmentStatusEnum(enum.Enum):
    """Qabul holati"""
    PENDING = "pending"  # Kutilmoqda
    CONFIRMED = "confirmed"  # Tasdiqlangan
    REJECTED = "rejected"  # Rad etilgan
    CANCELLED = "cancelled"  # Bekor qilingan
    COMPLETED = "completed"  # Yakunlangan
    NO_SHOW = "no_show"  # Kelmagan


class AppointmentTypeEnum(enum.Enum):
    """Qabul turi"""
    CONSULTATION = "consultation"  # Konsultatsiya
    TREATMENT = "treatment"  # Davolash
    CHECKUP = "checkup"  # Tekshiruv
    EMERGENCY = "emergency"  # Shoshilinch


class Appointment(BaseModel):
    """Qabul modeli"""
    
    __tablename__ = "appointments"
    
    # Foreign keys
    user_id = Column(
        Integer, 
        ForeignKey("users.id", ondelete="CASCADE"), 
        nullable=False,
        index=True,
        comment="Mijoz ID"
    )
    
    dentist_id = Column(
        Integer, 
        ForeignKey("dentists.id", ondelete="CASCADE"), 
        nullable=False,
        index=True,
        comment="Stomatolog ID"
    )
    
    # Qabul vaqti
    appointment_date = Column(
        DateTime(timezone=True), 
        nullable=False,
        index=True,
        comment="Qabul sanasi va vaqti"
    )
    
    duration_minutes = Column(
        Integer, 
        default=60,
        comment="Davomiyligi (daqiqa)"
    )
    
    # Qabul ma'lumotlari
    appointment_type = Column(
        Enum(AppointmentTypeEnum), 
        default=AppointmentTypeEnum.CONSULTATION,
        nullable=False,
        comment="Qabul turi"
    )
    
    status = Column(
        Enum(AppointmentStatusEnum), 
        default=AppointmentStatusEnum.PENDING,
        nullable=False,
        index=True,
        comment="Qabul holati"
    )
    
    # Mijoz ma'lumotlari
    patient_name = Column(
        String(200), 
        nullable=False,
        comment="Bemor ismi"
    )
    
    patient_age = Column(
        Integer, 
        nullable=True,
        comment="Bemor yoshi"
    )
    
    patient_phone = Column(
        String(20), 
        nullable=False,
        comment="Bemor telefoni"
    )
    
    # Qo'shimcha ma'lumotlar
    complaint = Column(
        Text, 
        nullable=True,
        comment="Shikoyat/muammo tavsifi"
    )
    
    notes = Column(
        Text, 
        nullable=True,
        comment="Qo'shimcha eslatmalar"
    )
    
    special_requirements = Column(
        Text, 
        nullable=True,
        comment="Maxsus talablar"
    )
    
    # Narx ma'lumotlari
    estimated_price = Column(
        Float, 
        nullable=True,
        comment="Taxminiy narx"
    )
    
    final_price = Column(
        Float, 
        nullable=True,
        comment="Yakuniy narx"
    )
    
    # Status o'zgarish tarixi
    confirmed_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Tasdiqlanган vaqt"
    )
    
    completed_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Yakunlangan vaqt"
    )
    
    cancelled_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Bekor qilingan vaqt"
    )
    
    # Bekor qilish/rad etish sababi
    cancellation_reason = Column(
        Text, 
        nullable=True,
        comment="Bekor qilish sababi"
    )
    
    rejection_reason = Column(
        Text, 
        nullable=True,
        comment="Rad etish sababi"
    )
    
    cancelled_by = Column(
        String(20), 
        nullable=True,
        comment="Kim tomonidan bekor qilingan (user/dentist/admin)"
    )
    
    # Eslatmalar
    reminder_24h_sent = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="24 soat oldin eslatma yuborilgan vaqt"
    )
    
    reminder_1h_sent = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="1 soat oldin eslatma yuborilgan vaqt"
    )
    
    # Admin ma'lumotlari
    admin_notes = Column(
        Text, 
        nullable=True,
        comment="Admin eslatmalari"
    )
    
    processed_by_admin = Column(
        Integer, 
        nullable=True,
        comment="Qaysi admin tomonidan qarab chiqilgan"
    )
    
    # Relationships
    user = relationship("User", back_populates="appointments")
    dentist = relationship("Dentist", back_populates="appointments")
    review = relationship("Review", back_populates="appointment", uselist=False)
    notifications = relationship("Notification", back_populates="appointment", cascade="all, delete-orphan")
    
    @property
    def is_past_due(self):
        """O'tgan vaqt ekanligini tekshirish"""
        return self.appointment_date < datetime.utcnow()
    
    @property
    def can_be_cancelled(self):
        """Bekor qilish mumkinligini tekshirish"""
        return (
            self.status in [AppointmentStatusEnum.PENDING, AppointmentStatusEnum.CONFIRMED] and
            not self.is_past_due
        )
    
    @property
    def can_be_confirmed(self):
        """Tasdiqlash mumkinligini tekshirish"""
        return (
            self.status == AppointmentStatusEnum.PENDING and
            not self.is_past_due
        )
    
    @property
    def needs_reminder_24h(self):
        """24 soatlik eslatma kerakligini tekshirish"""
        if self.reminder_24h_sent or self.status != AppointmentStatusEnum.CONFIRMED:
            return False
        
        time_diff = self.appointment_date - datetime.utcnow()
        return time_diff.total_seconds() <= 24 * 3600  # 24 soat
    
    @property
    def needs_reminder_1h(self):
        """1 soatlik eslatma kerakligini tekshirish"""
        if self.reminder_1h_sent or self.status != AppointmentStatusEnum.CONFIRMED:
            return False
        
        time_diff = self.appointment_date - datetime.utcnow()
        return time_diff.total_seconds() <= 3600  # 1 soat
    
    def get_status_display(self):
        """Status nomini olish"""
        statuses = {
            AppointmentStatusEnum.PENDING: "Kutilmoqda",
            AppointmentStatusEnum.CONFIRMED: "Tasdiqlangan",
            AppointmentStatusEnum.REJECTED: "Rad etilgan",
            AppointmentStatusEnum.CANCELLED: "Bekor qilingan",
            AppointmentStatusEnum.COMPLETED: "Yakunlangan",
            AppointmentStatusEnum.NO_SHOW: "Kelmagan"
        }
        return statuses.get(self.status, "Noma'lum")
    
    def get_type_display(self):
        """Qabul turi nomini olish"""
        types = {
            AppointmentTypeEnum.CONSULTATION: "Konsultatsiya",
            AppointmentTypeEnum.TREATMENT: "Davolash",
            AppointmentTypeEnum.CHECKUP: "Tekshiruv",
            AppointmentTypeEnum.EMERGENCY: "Shoshilinch"
        }
        return types.get(self.appointment_type, "Noma'lum")
    
    def confirm(self):
        """Qabulni tasdiqlash"""
        self.status = AppointmentStatusEnum.CONFIRMED
        self.confirmed_at = datetime.utcnow()
    
    def reject(self, reason: str = None):
        """Qabulni rad etish"""
        self.status = AppointmentStatusEnum.REJECTED
        self.rejection_reason = reason
    
    def cancel(self, reason: str = None, cancelled_by: str = None):
        """Qabulni bekor qilish"""
        self.status = AppointmentStatusEnum.CANCELLED
        self.cancellation_reason = reason
        self.cancelled_by = cancelled_by
        self.cancelled_at = datetime.utcnow()
    
    def complete(self, final_price: float = None):
        """Qabulni yakunlash"""
        self.status = AppointmentStatusEnum.COMPLETED
        self.completed_at = datetime.utcnow()
        if final_price:
            self.final_price = final_price
    
    def mark_no_show(self):
        """Kelmaganligini belgilash"""
        self.status = AppointmentStatusEnum.NO_SHOW
    
    def __repr__(self):
        return f"<Appointment(id={self.id}, user_id={self.user_id}, dentist_id={self.dentist_id}, date={self.appointment_date})>"