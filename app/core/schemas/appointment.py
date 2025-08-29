from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
from .base import BaseResponseSchema
from app.core.models.appointment import AppointmentStatusEnum, AppointmentTypeEnum


class AppointmentCreateSchema(BaseModel):
    user_id: int = Field(..., gt=0, description="Foydalanuvchi ID")
    dentist_id: int = Field(..., gt=0, description="Stomatolog ID")
    appointment_date: datetime = Field(..., description="Qabul sanasi va vaqti")
    duration_minutes: int = Field(default=60, ge=30, le=180, description="Davomiyligi (daqiqa)")
    appointment_type: AppointmentTypeEnum = Field(default=AppointmentTypeEnum.CONSULTATION)
    patient_name: str = Field(..., min_length=2, max_length=200, description="Bemor ismi")
    patient_phone: str = Field(..., description="Bemor telefoni")
    patient_age: Optional[int] = Field(None, ge=1, le=120, description="Bemor yoshi")
    complaint: Optional[str] = Field(None, description="Shikoyat/muammo tavsifi")
    notes: Optional[str] = Field(None, description="Qo'shimcha eslatmalar")
    special_requirements: Optional[str] = Field(None, description="Maxsus talablar")
    
    @validator('appointment_date')
    def validate_appointment_date(cls, v):
        if v <= datetime.utcnow():
            raise ValueError("Qabul vaqti kelajakda bo'lishi kerak")
        
        # Check if appointment is within business hours (8 AM - 10 PM)
        hour = v.hour
        if not (8 <= hour <= 22):
            raise ValueError("Qabul vaqti ish soatlari ichida bo'lishi kerak (8:00 - 22:00)")
        
        # Check if it's not on Sunday
        if v.weekday() == 6:
            raise ValueError("Yakshanba kuni qabul mavjud emas")
        
        return v
    
    @validator('patient_phone')
    def validate_patient_phone(cls, v):
        import re
        if not re.match(r'^(\+998|998)?[0-9]{9}$', v):
            raise ValueError("Noto'g'ri telefon raqam formati")
        return v
    
    @validator('patient_name')
    def validate_patient_name(cls, v):
        if not v.strip():
            raise ValueError("Bemor ismi bo'sh bo'lishi mumkin emas")
        return v.strip()


class AppointmentUpdateSchema(BaseModel):
    appointment_date: Optional[datetime] = Field(None)
    duration_minutes: Optional[int] = Field(None, ge=30, le=180)
    appointment_type: Optional[AppointmentTypeEnum] = Field(None)
    patient_name: Optional[str] = Field(None, min_length=2, max_length=200)
    patient_phone: Optional[str] = Field(None)
    patient_age: Optional[int] = Field(None, ge=1, le=120)
    complaint: Optional[str] = Field(None)
    notes: Optional[str] = Field(None)
    special_requirements: Optional[str] = Field(None)
    estimated_price: Optional[float] = Field(None, ge=0)
    
    @validator('appointment_date')
    def validate_appointment_date(cls, v):
        if v and v <= datetime.utcnow():
            raise ValueError("Qabul vaqti kelajakda bo'lishi kerak")
        return v
    
    @validator('patient_phone')
    def validate_patient_phone(cls, v):
        if v:
            import re
            if not re.match(r'^(\+998|998)?[0-9]{9}$', v):
                raise ValueError("Noto'g'ri telefon raqam formati")
        return v


class AppointmentStatusUpdateSchema(BaseModel):
    status: AppointmentStatusEnum = Field(..., description="Yangi holat")
    reason: Optional[str] = Field(None, description="Sabab")
    admin_notes: Optional[str] = Field(None, description="Admin eslatmalari")
    final_price: Optional[float] = Field(None, ge=0, description="Yakuniy narx")


class AppointmentCancelSchema(BaseModel):
    reason: Optional[str] = Field(None, description="Bekor qilish sababi")
    cancelled_by: str = Field(..., description="Kim tomonidan bekor qilingan")


class AppointmentResponseSchema(BaseResponseSchema):
    user_id: int
    dentist_id: int
    appointment_date: datetime
    duration_minutes: int
    appointment_type: AppointmentTypeEnum
    status: AppointmentStatusEnum
    patient_name: str
    patient_phone: str
    patient_age: Optional[int]
    complaint: Optional[str]
    notes: Optional[str]
    special_requirements: Optional[str]
    estimated_price: Optional[float]
    final_price: Optional[float]
    confirmed_at: Optional[datetime]
    completed_at: Optional[datetime]
    cancelled_at: Optional[datetime]
    cancellation_reason: Optional[str]
    rejection_reason: Optional[str]
    cancelled_by: Optional[str]
    reminder_24h_sent: Optional[datetime]
    reminder_1h_sent: Optional[datetime]
    admin_notes: Optional[str]
    processed_by_admin: Optional[int]
    
    # Nested objects (will be populated by service)
    user_name: Optional[str] = Field(None, description="Foydalanuvchi ismi")
    dentist_name: Optional[str] = Field(None, description="Stomatolog ismi")
    clinic_name: Optional[str] = Field(None, description="Klinika nomi")


class AppointmentDetailSchema(BaseModel):
    id: int
    appointment_date: datetime
    duration_minutes: int
    appointment_type: AppointmentTypeEnum
    status: AppointmentStatusEnum
    patient_name: str
    patient_phone: str
    patient_age: Optional[int]
    complaint: Optional[str]
    notes: Optional[str]
    estimated_price: Optional[float]
    final_price: Optional[float]
    
    # User info
    user_id: int
    user_name: str
    user_phone: str
    
    # Dentist info
    dentist_id: int
    dentist_name: str
    clinic_name: str
    clinic_address: str
    
    # Status info
    status_display: str
    can_be_cancelled: bool
    can_be_confirmed: bool
    is_past_due: bool
    
    # Timestamps
    created_at: datetime
    confirmed_at: Optional[datetime]
    completed_at: Optional[datetime]
    cancelled_at: Optional[datetime]


class AppointmentSearchSchema(BaseModel):
    user_id: Optional[int] = Field(None, description="Foydalanuvchi ID")
    dentist_id: Optional[int] = Field(None, description="Stomatolog ID")
    status: Optional[AppointmentStatusEnum] = Field(None, description="Holat")
    appointment_type: Optional[AppointmentTypeEnum] = Field(None, description="Tur")
    date_from: Optional[datetime] = Field(None, description="Boshlanish sanasi")
    date_to: Optional[datetime] = Field(None, description="Tugash sanasi")
    patient_name: Optional[str] = Field(None, description="Bemor ismi")
    patient_phone: Optional[str] = Field(None, description="Bemor telefoni")


class AppointmentSearchResponseSchema(BaseModel):
    appointments: list[AppointmentResponseSchema]
    total: int
    page: int
    per_page: int
    search_params: AppointmentSearchSchema


class AppointmentStatisticsSchema(BaseModel):
    total_appointments: int
    pending_appointments: int
    confirmed_appointments: int
    completed_appointments: int
    cancelled_appointments: int
    no_show_appointments: int
    today_appointments: int
    this_week_appointments: int
    this_month_appointments: int
    average_duration: float
    completion_rate: float
    cancellation_rate: float


class AppointmentTimeSlotSchema(BaseModel):
    date: datetime
    is_available: bool
    duration_minutes: int = 60


class AppointmentTimeSlotRequestSchema(BaseModel):
    dentist_id: int = Field(..., gt=0)
    date_from: datetime = Field(...)
    date_to: datetime = Field(...)
    duration_minutes: int = Field(default=60, ge=30, le=180)
    
    @validator('date_to')
    def validate_date_range(cls, v, values):
        if 'date_from' in values and v <= values['date_from']:
            raise ValueError("Tugash sanasi boshlanish sanasidan katta bo'lishi kerak")
        return v


class AppointmentReminderSchema(BaseModel):
    appointment_id: int
    reminder_type: str  # "24h" or "1h"
    scheduled_time: datetime
    message_template: str