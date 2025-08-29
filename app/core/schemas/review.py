from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
from .base import BaseResponseSchema
from app.core.models.review import ReviewStatusEnum


class ReviewCreateSchema(BaseModel):
    user_id: int = Field(..., gt=0, description="Foydalanuvchi ID")
    dentist_id: int = Field(..., gt=0, description="Stomatolog ID")
    appointment_id: int = Field(..., gt=0, description="Qabul ID")
    rating: int = Field(..., ge=1, le=5, description="Baho (1-5)")
    comment: Optional[str] = Field(None, max_length=1000, description="Sharh matni")
    
    # Detailed ratings (optional)
    service_quality: Optional[int] = Field(None, ge=1, le=5, description="Xizmat sifati")
    professionalism: Optional[int] = Field(None, ge=1, le=5, description="Professionallik")
    communication: Optional[int] = Field(None, ge=1, le=5, description="Muloqot")
    cleanliness: Optional[int] = Field(None, ge=1, le=5, description="Tozalik")
    value_for_money: Optional[int] = Field(None, ge=1, le=5, description="Narx-sifat nisbati")
    
    # Would recommend?
    would_recommend: bool = Field(default=True, description="Tavsiya qilasizmi")
    
    @validator('comment')
    def validate_comment(cls, v):
        if v:
            v = v.strip()
            if len(v) < 3:
                raise ValueError("Sharh kamida 3 ta belgi bo'lishi kerak")
            # Check for inappropriate content (simple check)
            inappropriate_words = ['spam', 'fake', 'test123']
            if any(word in v.lower() for word in inappropriate_words):
                raise ValueError("Sharh noto'g'ri kontent bo'lishi mumkin emas")
        return v


class ReviewUpdateSchema(BaseModel):
    rating: Optional[int] = Field(None, ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=1000)
    service_quality: Optional[int] = Field(None, ge=1, le=5)
    professionalism: Optional[int] = Field(None, ge=1, le=5)
    communication: Optional[int] = Field(None, ge=1, le=5)
    cleanliness: Optional[int] = Field(None, ge=1, le=5)
    value_for_money: Optional[int] = Field(None, ge=1, le=5)
    would_recommend: Optional[bool] = Field(None)
    
    @validator('comment')
    def validate_comment(cls, v):
        if v:
            v = v.strip()
            if len(v) < 3:
                raise ValueError("Sharh kamida 3 ta belgi bo'lishi kerak")
        return v


class ReviewModerationSchema(BaseModel):
    status: ReviewStatusEnum = Field(..., description="Yangi holat")
    admin_notes: Optional[str] = Field(None, description="Admin eslatmalari")
    moderation_reason: Optional[str] = Field(None, description="Moderatsiya sababi")


class ReviewResponseSchema(BaseResponseSchema):
    user_id: int
    dentist_id: int
    appointment_id: int
    rating: int
    comment: Optional[str]
    service_quality: Optional[int]
    professionalism: Optional[int]
    communication: Optional[int]
    cleanliness: Optional[int]
    value_for_money: Optional[int]
    would_recommend: bool
    status: ReviewStatusEnum
    admin_notes: Optional[str]
    moderation_reason: Optional[str]
    moderated_by: Optional[int]
    moderated_at: Optional[datetime]
    
    # Nested info
    user_name: Optional[str] = Field(None, description="Foydalanuvchi ismi")
    dentist_name: Optional[str] = Field(None, description="Stomatolog ismi")
    clinic_name: Optional[str] = Field(None, description="Klinika nomi")


class ReviewDetailSchema(BaseModel):
    id: int
    rating: int
    comment: Optional[str]
    service_quality: Optional[int]
    professionalism: Optional[int]
    communication: Optional[int]
    cleanliness: Optional[int]
    value_for_money: Optional[int]
    would_recommend: bool
    status: ReviewStatusEnum
    created_at: datetime
    
    # User info
    user_id: int
    user_name: str
    
    # Dentist info
    dentist_id: int
    dentist_name: str
    clinic_name: str
    
    # Appointment info
    appointment_id: int
    appointment_date: datetime
    
    # Moderation info
    admin_notes: Optional[str]
    moderation_reason: Optional[str]
    moderated_at: Optional[datetime]