from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
from .base import BaseResponseSchema
from app.core.models.user import GenderEnum, LanguageEnum


class UserCreateSchema(BaseModel):
    telegram_id: int = Field(..., gt=0, description="Telegram user ID")
    first_name: str = Field(..., min_length=1, max_length=100, description="Ism")
    last_name: Optional[str] = Field(None, max_length=100, description="Familiya")
    username: Optional[str] = Field(None, max_length=100, description="Telegram username")
    phone_number: str = Field(..., description="Telefon raqam")
    age: Optional[int] = Field(None, ge=1, le=120, description="Yoshi")
    gender: Optional[GenderEnum] = Field(None, description="Jinsi")
    language: LanguageEnum = Field(default=LanguageEnum.UZBEK, description="Interface tili")
    
    @validator('phone_number')
    def validate_phone(cls, v):
        if not v:
            raise ValueError("Telefon raqam kiritilishi shart")
        # Basic phone validation
        import re
        if not re.match(r'^(\+998|998)?[0-9]{9}$', v):
            raise ValueError("Noto'g'ri telefon raqam formati")
        return v
    
    @validator('username')
    def validate_username(cls, v):
        if v:
            v = v.lstrip('@')
            if len(v) < 5 or len(v) > 32:
                raise ValueError("Username uzunligi 5-32 ta belgi bo'lishi kerak")
        return v


class UserUpdateSchema(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    username: Optional[str] = Field(None, max_length=100)
    phone_number: Optional[str] = Field(None)
    age: Optional[int] = Field(None, ge=1, le=120)
    gender: Optional[GenderEnum] = Field(None)
    language: Optional[LanguageEnum] = Field(None)
    
    @validator('phone_number')
    def validate_phone(cls, v):
        if v:
            import re
            if not re.match(r'^(\+998|998)?[0-9]{9}$', v):
                raise ValueError("Noto'g'ri telefon raqam formati")
        return v


class UserLocationUpdateSchema(BaseModel):
    latitude: float = Field(..., ge=-90, le=90, description="Kenglik")
    longitude: float = Field(..., ge=-180, le=180, description="Uzunlik")
    region: Optional[str] = Field(None, max_length=100, description="Viloyat")
    district: Optional[str] = Field(None, max_length=100, description="Tuman")
    address: Optional[str] = Field(None, description="To'liq manzil")


class UserResponseSchema(BaseResponseSchema):
    telegram_id: int
    first_name: str
    last_name: Optional[str]
    username: Optional[str]
    phone_number: str
    age: Optional[int]
    gender: Optional[GenderEnum]
    latitude: Optional[float]
    longitude: Optional[float]
    region: Optional[str]
    district: Optional[str]
    address: Optional[str]
    language: LanguageEnum
    last_activity: Optional[datetime]
    message_count: int
    appointments_count: int = 0
    reviews_count: int = 0
    
    @property
    def full_name(self) -> str:
        if self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.first_name
    
    @property
    def display_name(self) -> str:
        if self.username:
            return f"@{self.username}"
        return self.full_name


class UserProfileSchema(BaseModel):
    telegram_id: int
    full_name: str
    display_name: str
    phone_number: str
    location_text: str
    language: LanguageEnum
    appointments_count: int
    reviews_count: int
    registration_date: datetime
    last_activity: Optional[datetime]


class UserSearchResponseSchema(BaseModel):
    users: list[UserResponseSchema]
    total: int
    page: int
    per_page: int


class UserStatisticsSchema(BaseModel):
    total_users: int
    active_users_7d: int
    active_users_30d: int
    users_with_phone: int
    users_with_location: int
    language_distribution: dict
    activity_rate_7d: float
    activity_rate_30d: float