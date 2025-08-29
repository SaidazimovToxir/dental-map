from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, List
from datetime import datetime
from .base import BaseResponseSchema
from app.core.models.payment import PaymentStatusEnum, PaymentMethodEnum, PaymentTypeEnum


class PaymentCreateSchema(BaseModel):
    dentist_id: int = Field(..., gt=0, description="Stomatolog ID")
    amount: float = Field(..., gt=0, description="To'lov miqdori")
    currency: str = Field(default="UZS", description="Valyuta")
    payment_type: PaymentTypeEnum = Field(default=PaymentTypeEnum.SUBSCRIPTION, description="To'lov turi")
    payment_method: PaymentMethodEnum = Field(..., description="To'lov usuli")
    subscription_months: int = Field(default=1, ge=1, le=12, description="Obuna davomiyligi (oy)")
    description: Optional[str] = Field(None, description="To'lov tavsifi")
    
    @validator('amount')
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError("To'lov miqdori 0 dan katta bo'lishi kerak")
        if v > 10_000_000:  # 10M UZS limit
            raise ValueError("To'lov miqdori juda katta")
        return v
    
    @validator('currency')
    def validate_currency(cls, v):
        allowed_currencies = ['UZS', 'USD']
        if v not in allowed_currencies:
            raise ValueError(f"Faqat {allowed_currencies} valyutalari qo'llab-quvvatlanadi")
        return v


class PaymentUpdateSchema(BaseModel):
    status: Optional[PaymentStatusEnum] = Field(None)
    external_transaction_id: Optional[str] = Field(None)
    gateway_response: Optional[Dict] = Field(None)
    error_message: Optional[str] = Field(None)
    error_code: Optional[str] = Field(None)
    admin_notes: Optional[str] = Field(None)


class PaymentRefundSchema(BaseModel):
    refund_amount: Optional[float] = Field(None, gt=0, description="Qaytariladigan summa")
    refund_reason: str = Field(..., min_length=3, description="Qaytarish sababi")
    
    @validator('refund_amount')
    def validate_refund_amount(cls, v):
        if v and v <= 0:
            raise ValueError("Qaytarish miqdori 0 dan katta bo'lishi kerak")
        return v


class PaymentResponseSchema(BaseResponseSchema):
    dentist_id: int
    amount: float
    currency: str
    payment_type: PaymentTypeEnum
    payment_method: PaymentMethodEnum
    status: PaymentStatusEnum
    subscription_start_date: Optional[datetime]
    subscription_end_date: Optional[datetime]
    subscription_months: int
    external_transaction_id: Optional[str]
    gateway_response: Optional[Dict]
    paid_at: Optional[datetime]
    failed_at: Optional[datetime]
    cancelled_at: Optional[datetime]
    description: Optional[str]
    notes: Optional[str]
    error_message: Optional[str]
    error_code: Optional[str]
    processed_by_admin: Optional[int]
    admin_notes: Optional[str]
    refund_amount: Optional[float]
    refunded_at: Optional[datetime]
    refund_reason: Optional[str]
    
    # Nested info
    dentist_name: Optional[str] = Field(None, description="Stomatolog ismi")
    clinic_name: Optional[str] = Field(None, description="Klinika nomi")


class PaymentDetailSchema(BaseModel):
    id: int
    amount: float
    currency: str
    payment_type: PaymentTypeEnum
    payment_method: PaymentMethodEnum
    status: PaymentStatusEnum
    description: Optional[str]
    created_at: datetime
    paid_at: Optional[datetime]
    
    # Subscription info
    subscription_start_date: Optional[datetime]
    subscription_end_date: Optional[datetime]
    subscription_months: int
    is_subscription_active: bool
    days_until_expiry: Optional[int]
    
    # Dentist info
    dentist_id: int
    dentist_name: str
    clinic_name: str
    
    # Gateway info
    external_transaction_id: Optional[str]
    payment_method_display: str
    status_display: str
    
    # Admin info
    admin_notes: Optional[str]
    processed_by_admin: Optional[int]


class PaymentSearchSchema(BaseModel):
    dentist_id: Optional[int] = Field(None, description="Stomatolog ID")
    status: Optional[PaymentStatusEnum] = Field(None, description="To'lov holati")
    payment_method: Optional[PaymentMethodEnum] = Field(None, description="To'lov usuli")
    payment_type: Optional[PaymentTypeEnum] = Field(None, description="To'lov turi")
    amount_from: Optional[float] = Field(None, ge=0, description="Minimal summa")
    amount_to: Optional[float] = Field(None, ge=0, description="Maksimal summa")
    date_from: Optional[datetime] = Field(None, description="Boshlanish sanasi")
    date_to: Optional[datetime] = Field(None, description="Tugash sanasi")
    external_transaction_id: Optional[str] = Field(None, description="Tashqi transaction ID")


class PaymentSearchResponseSchema(BaseModel):
    payments: List[PaymentResponseSchema]
    total: int
    page: int
    per_page: int
    search_params: PaymentSearchSchema


class PaymentStatisticsSchema(BaseModel):
    total_payments: int
    successful_payments: int
    failed_payments: int
    pending_payments: int
    cancelled_payments: int
    refunded_payments: int
    success_rate: float
    total_revenue: float
    monthly_revenue: float
    average_payment: float
    
    # By payment method
    click_payments: int
    payme_payments: int
    uzcard_payments: int
    humo_payments: int
    cash_payments: int
    
    # By payment type
    subscription_payments: int
    one_time_payments: int
    penalty_payments: int
    
    # Revenue by method
    revenue_by_method: Dict[str, Dict[str, float]]


class SubscriptionStatusSchema(BaseModel):
    dentist_id: int
    dentist_name: str
    clinic_name: str
    is_active: bool
    subscription_start_date: Optional[datetime]
    subscription_end_date: Optional[datetime]
    days_until_expiry: Optional[int]
    is_expired: bool
    needs_renewal_reminder: bool
    last_payment_date: Optional[datetime]
    last_payment_amount: Optional[float]


class PaymentGatewayResponseSchema(BaseModel):
    success: bool
    payment_url: Optional[str] = Field(None, description="To'lov havolasi")
    transaction_id: Optional[str] = Field(None, description="Transaction ID")
    error_message: Optional[str] = Field(None, description="Xato xabari")
    gateway_data: Optional[Dict] = Field(None, description="Gateway javob ma'lumotlari")


class PaymentWebhookSchema(BaseModel):
    gateway: str = Field(..., description="To'lov tizimi nomi")
    transaction_id: str = Field(..., description="Transaction ID")
    status: str = Field(..., description="To'lov holati")
    amount: float = Field(..., description="Summa")
    currency: str = Field(default="UZS", description="Valyuta")
    order_id: Optional[str] = Field(None, description="Buyurtma ID")
    signature: Optional[str] = Field(None, description="Imzo")
    raw_data: Dict = Field(..., description="To'liq webhook ma'lumotlari")