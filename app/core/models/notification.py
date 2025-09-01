"""
Notification (Bildirishnoma) model
"""
from sqlalchemy import BigInteger, Column, String, Integer, DateTime, Text, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from .base import BaseModel
from datetime import datetime
import enum
from sqlalchemy import Enum


class NotificationTypeEnum(enum.Enum):
    """Bildirishnoma turi"""
    APPOINTMENT_REMINDER = "appointment_reminder"  # Qabul eslatmasi
    APPOINTMENT_CONFIRMED = "appointment_confirmed"  # Qabul tasdiqlandi
    APPOINTMENT_CANCELLED = "appointment_cancelled"  # Qabul bekor qilindi
    ADMIN_NOTIFICATION = "admin_notification"
    PAYMENT_REMINDER = "payment_reminder"  # To'lov eslatmasi
    PAYMENT_SUCCESS = "payment_success"  # To'lov muvaffaqiyatli
    PAYMENT_FAILED = "payment_failed"  # To'lov muvaffaqiyatsiz
    DENTIST_PENDING = "dentist_pending"  # Stomatolog arizasi kutilmoqda
    DENTIST_APPROVED = "dentist_approved"  # Stomatolog tasdiqlandi
    DENTIST_REJECTED = "dentist_rejected"  # Stomatolog rad etildi
    REVIEW_RECEIVED = "review_received"  # Yangi sharh keldi
    BROADCAST = "broadcast"  # Ommaviy xabar
    SYSTEM = "system"  # Tizim xabari


class NotificationStatusEnum(enum.Enum):
    """Bildirishnoma holati"""
    PENDING = "pending"  # Kutilmoqda
    SENT = "sent"  # Yuborildi
    DELIVERED = "delivered"  # Yetkazildi
    FAILED = "failed"  # Yuborilmadi
    READ = "read"  # O'qildi


class NotificationTargetEnum(enum.Enum):
    """Bildirishnoma manzili"""
    USER = "user"  # Foydalanuvchi
    DENTIST = "dentist"  # Stomatolog
    ADMIN = "admin"  # Admin
    ALL_USERS = "all_users"  # Barcha foydalanuvchilar
    ALL_DENTISTS = "all_dentists"  # Barcha stomatologlar


class Notification(BaseModel):
    """Bildirishnoma modeli"""
    
    __tablename__ = "notifications"
    
    # Foreign keys (ixtiyoriy)
    user_id = Column(
        BigInteger, 
        ForeignKey("users.id", ondelete="CASCADE"), 
        nullable=True,
        index=True,
        comment="Foydalanuvchi ID (agar shaxsiy xabar bo'lsa)"
    )
    
    dentist_id = Column(
        BigInteger, 
        ForeignKey("dentists.id", ondelete="CASCADE"), 
        nullable=True,
        index=True,
        comment="Stomatolog ID (agar stomatolog uchun xabar bo'lsa)"
    )
    
    appointment_id = Column(
        BigInteger, 
        ForeignKey("appointments.id", ondelete="CASCADE"), 
        nullable=True,
        comment="Qabul ID (agar qabul bilan bog'liq bo'lsa)"
    )
    
    # Bildirishnoma ma'lumotlari
    notification_type = Column(
        Enum(NotificationTypeEnum), 
        nullable=False,
        comment="Bildirishnoma turi"
    )
    
    target_type = Column(
        Enum(NotificationTargetEnum), 
        nullable=False,
        comment="Kimga yuboriladi"
    )
    
    status = Column(
        Enum(NotificationStatusEnum), 
        default=NotificationStatusEnum.PENDING,
        nullable=False,
        index=True,
        comment="Bildirishnoma holati"
    )
    
    # Xabar matni
    title = Column(
        String(200), 
        nullable=False,
        comment="Xabar sarlavhasi"
    )
    
    message = Column(
        Text, 
        nullable=False,
        comment="Xabar matni"
    )
    
    # Qo'shimcha ma'lumotlar
    extra_data = Column(
        JSON, 
        nullable=True,
        comment="Qo'shimcha ma'lumotlar (tugmalar, rasmlar va boshqalar)"
    )
    
    # Vaqt ma'lumotlari
    scheduled_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Rejalashtirilgan yuborish vaqti"
    )
    
    sent_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Yuborilgan vaqt"
    )
    
    delivered_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Yetkazilgan vaqt"
    )
    
    read_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="O'qilgan vaqt"
    )
    
    # Xato ma'lumotlari
    error_message = Column(
        Text, 
        nullable=True,
        comment="Xato xabari"
    )
    
    retry_count = Column(
        Integer, 
        default=0,
        comment="Qayta urinish soni"
    )
    
    max_retries = Column(
        Integer, 
        default=3,
        comment="Maksimal qayta urinish soni"
    )
    
    # Admin ma'lumotlari (agar admin yuborgan bo'lsa)
    created_by_admin = Column(
        Integer, 
        nullable=True,
        comment="Qaysi admin tomonidan yaratilgan"
    )
    
    # Til
    language = Column(
        String(10), 
        default="uz",
        comment="Xabar tili"
    )
    
    # Relationships
    user = relationship("User", back_populates="notifications")
    dentist = relationship("Dentist", back_populates="notifications")
    appointment = relationship("Appointment", back_populates="notifications")
    
    @property
    def is_scheduled(self):
        """Rejalashtirilgan bildirishnoma ekanligini tekshirish"""
        return self.scheduled_at is not None and self.scheduled_at > datetime.utcnow()
    
    @property
    def is_ready_to_send(self):
        """Yuborish uchun tayyor ekanligini tekshirish"""
        if self.status != NotificationStatusEnum.PENDING:
            return False
        
        if self.scheduled_at and self.scheduled_at > datetime.utcnow():
            return False
        
        return True
    
    @property
    def can_retry(self):
        """Qayta urinish mumkinligini tekshirish"""
        return (
            self.status == NotificationStatusEnum.FAILED and
            self.retry_count < self.max_retries
        )
    
    def get_type_display(self):
        """Bildirishnoma turi nomini olish"""
        types = {
            NotificationTypeEnum.APPOINTMENT_REMINDER: "Qabul eslatmasi",
            NotificationTypeEnum.APPOINTMENT_CONFIRMED: "Qabul tasdiqlandi",
            NotificationTypeEnum.APPOINTMENT_CANCELLED: "Qabul bekor qilindi",
            NotificationTypeEnum.PAYMENT_REMINDER: "To'lov eslatmasi",
            NotificationTypeEnum.PAYMENT_SUCCESS: "To'lov muvaffaqiyatli",
            NotificationTypeEnum.PAYMENT_FAILED: "To'lov muvaffaqiyatsiz",
            NotificationTypeEnum.DENTIST_APPROVED: "Stomatolog tasdiqlandi",
            NotificationTypeEnum.DENTIST_REJECTED: "Stomatolog rad etildi",
            NotificationTypeEnum.REVIEW_RECEIVED: "Yangi sharh",
            NotificationTypeEnum.BROADCAST: "Ommaviy xabar",
            NotificationTypeEnum.SYSTEM: "Tizim xabari"
        }
        return types.get(self.notification_type, "Noma'lum")
    
    def get_status_display(self):
        """Status nomini olish"""
        statuses = {
            NotificationStatusEnum.PENDING: "Kutilmoqda",
            NotificationStatusEnum.SENT: "Yuborildi",
            NotificationStatusEnum.DELIVERED: "Yetkazildi",
            NotificationStatusEnum.FAILED: "Yuborilmadi",
            NotificationStatusEnum.READ: "O'qildi"
        }
        return statuses.get(self.status, "Noma'lum")
    
    def mark_as_sent(self):
        """Yuborildi deb belgilash"""
        self.status = NotificationStatusEnum.SENT
        self.sent_at = datetime.utcnow()
    
    def mark_as_delivered(self):
        """Yetkazildi deb belgilash"""
        self.status = NotificationStatusEnum.DELIVERED
        self.delivered_at = datetime.utcnow()
    
    def mark_as_failed(self, error_message: str = None):
        """Yuborilmadi deb belgilash"""
        self.status = NotificationStatusEnum.FAILED
        self.error_message = error_message
        self.retry_count += 1
    
    def mark_as_read(self):
        """O'qildi deb belgilash"""
        self.status = NotificationStatusEnum.READ
        self.read_at = datetime.utcnow()
    
    def schedule(self, send_time: datetime):
        """Kechiktirib yuborish uchun rejalashtirish"""
        self.scheduled_at = send_time
    
    def retry(self):
        """Qayta yuborishga tayorlash"""
        if self.can_retry:
            self.status = NotificationStatusEnum.PENDING
            self.error_message = None
    
    def __repr__(self):
        return f"<Notification(id={self.id}, type={self.notification_type.value}, status={self.status.value})>"