"""
Payment (To'lov) model
"""
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from .base import BaseModel
from datetime import datetime, timedelta
import enum
from sqlalchemy import Enum


class PaymentStatusEnum(enum.Enum):
    """To'lov holati"""
    PENDING = "pending"  # Kutilmoqda
    PROCESSING = "processing"  # Jarayonda
    COMPLETED = "completed"  # To'langan
    FAILED = "failed"  # Muvaffaqiyatsiz
    CANCELLED = "cancelled"  # Bekor qilingan
    REFUNDED = "refunded"  # Qaytarilgan


class PaymentMethodEnum(enum.Enum):
    """To'lov usuli"""
    CLICK = "click"  # Click
    PAYME = "payme"  # Payme
    UZCARD = "uzcard"  # UzCard
    HUMO = "humo"  # Humo
    CASH = "cash"  # Naqd
    BANK_TRANSFER = "bank_transfer"  # Bank o'tkazmasi


class PaymentTypeEnum(enum.Enum):
    """To'lov turi"""
    SUBSCRIPTION = "subscription"  # Oylik obuna
    ONE_TIME = "one_time"  # Bir martalik to'lov
    PENALTY = "penalty"  # Jarima


class Payment(BaseModel):
    """To'lov modeli"""
    
    __tablename__ = "payments"
    
    # Foreign key
    dentist_id = Column(
        Integer, 
        ForeignKey("dentists.id", ondelete="CASCADE"), 
        nullable=False,
        index=True,
        comment="Stomatolog ID"
    )
    
    # To'lov ma'lumotlari
    amount = Column(
        Float, 
        nullable=False,
        comment="To'lov miqdori"
    )
    
    currency = Column(
        String(10), 
        default="UZS",
        comment="Valyuta"
    )
    
    payment_type = Column(
        Enum(PaymentTypeEnum), 
        default=PaymentTypeEnum.SUBSCRIPTION,
        nullable=False,
        comment="To'lov turi"
    )
    
    payment_method = Column(
        Enum(PaymentMethodEnum), 
        nullable=False,
        comment="To'lov usuli"
    )
    
    status = Column(
        Enum(PaymentStatusEnum), 
        default=PaymentStatusEnum.PENDING,
        nullable=False,
        index=True,
        comment="To'lov holati"
    )
    
    # Obuna ma'lumotlari
    subscription_start_date = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Obuna boshlanish sanasi"
    )
    
    subscription_end_date = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Obuna tugash sanasi"
    )
    
    subscription_months = Column(
        Integer, 
        default=1,
        comment="Obuna davomiyligi (oy)"
    )
    
    # Tashqi payment gateway ma'lumotlari
    external_transaction_id = Column(
        String(200), 
        nullable=True,
        unique=True,
        comment="Tashqi tizim transaction ID"
    )
    
    gateway_response = Column(
        JSON, 
        nullable=True,
        comment="Payment gateway javob ma'lumotlari"
    )
    
    # Vaqt ma'lumotlari
    paid_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="To'langan vaqt"
    )
    
    failed_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Muvaffaqiyatsiz bo'lgan vaqt"
    )
    
    cancelled_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Bekor qilingan vaqt"
    )
    
    # Qo'shimcha ma'lumotlar
    description = Column(
        Text, 
        nullable=True,
        comment="To'lov tavsifi"
    )
    
    notes = Column(
        Text, 
        nullable=True,
        comment="Qo'shimcha eslatmalar"
    )
    
    # Xato ma'lumotlari
    error_message = Column(
        Text, 
        nullable=True,
        comment="Xato xabari"
    )
    
    error_code = Column(
        String(50), 
        nullable=True,
        comment="Xato kodi"
    )
    
    # Admin ma'lumotlari
    processed_by_admin = Column(
        Integer, 
        nullable=True,
        comment="Qaysi admin tomonidan qarab chiqilgan"
    )
    
    admin_notes = Column(
        Text, 
        nullable=True,
        comment="Admin eslatmalari"
    )
    
    # Refund ma'lumotlari
    refund_amount = Column(
        Float, 
        nullable=True,
        comment="Qaytarilgan summa"
    )
    
    refunded_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Qaytarilgan vaqt"
    )
    
    refund_reason = Column(
        Text, 
        nullable=True,
        comment="Qaytarish sababi"
    )
    
    # Relationship
    dentist = relationship("Dentist", back_populates="payments")
    
    @property
    def is_subscription_active(self):
        """Obuna faolligini tekshirish"""
        if not self.subscription_end_date or self.status != PaymentStatusEnum.COMPLETED:
            return False
        return self.subscription_end_date > datetime.utcnow()
    
    @property
    def days_until_expiry(self):
        """Obuna tugashiga qolgan kunlar"""
        if not self.subscription_end_date:
            return None
        
        time_diff = self.subscription_end_date - datetime.utcnow()
        return max(0, time_diff.days)
    
    @property
    def is_expired(self):
        """Obuna muddati tugaganligini tekshirish"""
        if not self.subscription_end_date:
            return False
        return self.subscription_end_date < datetime.utcnow()
    
    @property
    def needs_renewal_reminder(self):
        """Yangilanish eslatmasi kerakligini tekshirish"""
        if not self.subscription_end_date or self.status != PaymentStatusEnum.COMPLETED:
            return False
        
        days_left = self.days_until_expiry
        return days_left is not None and days_left <= 3  # 3 kun qolganda eslatma
    
    def get_status_display(self):
        """Status nomini olish"""
        statuses = {
            PaymentStatusEnum.PENDING: "Kutilmoqda",
            PaymentStatusEnum.PROCESSING: "Jarayonda",
            PaymentStatusEnum.COMPLETED: "To'langan",
            PaymentStatusEnum.FAILED: "Muvaffaqiyatsiz",
            PaymentStatusEnum.CANCELLED: "Bekor qilingan",
            PaymentStatusEnum.REFUNDED: "Qaytarilgan"
        }
        return statuses.get(self.status, "Noma'lum")
    
    def get_method_display(self):
        """To'lov usuli nomini olish"""
        methods = {
            PaymentMethodEnum.CLICK: "Click",
            PaymentMethodEnum.PAYME: "Payme",
            PaymentMethodEnum.UZCARD: "UzCard",
            PaymentMethodEnum.HUMO: "Humo",
            PaymentMethodEnum.CASH: "Naqd pul",
            PaymentMethodEnum.BANK_TRANSFER: "Bank o'tkazmasi"
        }
        return methods.get(self.payment_method, "Noma'lum")
    
    def get_type_display(self):
        """To'lov turi nomini olish"""
        types = {
            PaymentTypeEnum.SUBSCRIPTION: "Oylik obuna",
            PaymentTypeEnum.ONE_TIME: "Bir martalik to'lov",
            PaymentTypeEnum.PENALTY: "Jarima"
        }
        return types.get(self.payment_type, "Noma'lum")
    
    def complete_payment(self):
        """To'lovni yakunlash"""
        self.status = PaymentStatusEnum.COMPLETED
        self.paid_at = datetime.utcnow()
        
        # Agar obuna to'lovi bo'lsa, obuna sanalarini belgilash
        if self.payment_type == PaymentTypeEnum.SUBSCRIPTION:
            self.subscription_start_date = datetime.utcnow()
            self.subscription_end_date = self.subscription_start_date + timedelta(days=30 * self.subscription_months)
    
    def fail_payment(self, error_message: str = None, error_code: str = None):
        """To'lovni muvaffaqiyatsiz deb belgilash"""
        self.status = PaymentStatusEnum.FAILED
        self.failed_at = datetime.utcnow()
        self.error_message = error_message
        self.error_code = error_code
    
    def cancel_payment(self, reason: str = None):
        """To'lovni bekor qilish"""
        self.status = PaymentStatusEnum.CANCELLED
        self.cancelled_at = datetime.utcnow()
        if reason:
            self.notes = reason
    
    def refund_payment(self, amount: float = None, reason: str = None):
        """To'lovni qaytarish"""
        self.status = PaymentStatusEnum.REFUNDED
        self.refunded_at = datetime.utcnow()
        self.refund_amount = amount or self.amount
        self.refund_reason = reason
    
    def extend_subscription(self, months: int = 1):
        """Obuna muddatini uzaytirish"""
        if self.subscription_end_date:
            self.subscription_end_date += timedelta(days=30 * months)
        else:
            self.subscription_start_date = datetime.utcnow()
            self.subscription_end_date = self.subscription_start_date + timedelta(days=30 * months)
        
        self.subscription_months += months
    
    def __repr__(self):
        return f"<Payment(id={self.id}, dentist_id={self.dentist_id}, amount={self.amount}, status={self.status.value})>"