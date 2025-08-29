from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict
from datetime import datetime
from .base import BaseResponseSchema
from app.core.models.dentist import DentistStatusEnum, DentistTypeEnum, WorkingHoursEnum


class DentistCreateSchema(BaseModel):
    telegram_id: int = Field(..., gt=0, description="Telegram user ID")
    first_name: str = Field(..., min_length=1, max_length=100, description="Ism")
    last_name: str = Field(..., min_length=1, max_length=100, description="Familiya")
    username: Optional[str] = Field(None, max_length=100, description="Telegram username")
    phone_number: str = Field(..., description="Telefon raqam")
    specialization: DentistTypeEnum = Field(default=DentistTypeEnum.ALL, description="Mutaxassislik turi")
    experience_years: int = Field(..., ge=0, le=50, description="Tajriba yillari")
    clinic_name: str = Field(..., min_length=2, max_length=200, description="Klinika nomi")
    clinic_address: str = Field(..., min_length=5, max_length=500, description="Klinika manzili")
    latitude: float = Field(..., ge=-90, le=90, description="Kenglik")
    longitude: float = Field(..., ge=-180, le=180, description="Uzunlik")
    region: str = Field(..., max_length=100, description="Viloyat")
    district: str = Field(..., max_length=100, description="Tuman")
    working_hours: WorkingHoursEnum = Field(default=WorkingHoursEnum.REGULAR, description="Ish vaqti")
    bio: Optional[str] = Field(None, description="Qisqa tavsif")
    
    @validator('phone_number')
    def validate_phone(cls, v):
        if not v:
            raise ValueError("Telefon raqam kiritilishi shart")
        import re
        if not re.match(r'^(\+998|998)?[0-9]{9}$', v):
            raise ValueError("Noto'g'ri telefon raqam formati")
        return v
    
    @validator('latitude', 'longitude')
    def validate_coordinates_uzbekistan(cls, v, field):
        # O'zbekiston chegaralari (taxminiy)
        if field.name == 'latitude' and not (37.0 <= v <= 45.5):
            raise ValueError("Latitude O'zbekiston chegaralarida bo'lishi kerak")
        if field.name == 'longitude' and not (56.0 <= v <= 73.2):
            raise ValueError("Longitude O'zbekiston chegaralarida bo'lishi kerak")
        return v


class DentistUpdateSchema(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    username: Optional[str] = Field(None, max_length=100)
    phone_number: Optional[str] = Field(None)
    specialization: Optional[DentistTypeEnum] = Field(None)
    experience_years: Optional[int] = Field(None, ge=0, le=50)
    clinic_name: Optional[str] = Field(None, min_length=2, max_length=200)
    clinic_address: Optional[str] = Field(None, min_length=5, max_length=500)
    working_hours: Optional[WorkingHoursEnum] = Field(None)
    bio: Optional[str] = Field(None)
    services: Optional[List[str]] = Field(None)
    
    @validator('phone_number')
    def validate_phone(cls, v):
        if v:
            import re
            if not re.match(r'^(\+998|998)?[0-9]{9}$', v):
                raise ValueError("Noto'g'ri telefon raqam formati")
        return v


class DentistLocationUpdateSchema(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    region: str = Field(..., max_length=100)
    district: str = Field(..., max_length=100)
    clinic_address: str = Field(..., min_length=5, max_length=500)
    
    @validator('latitude', 'longitude')
    def validate_coordinates_uzbekistan(cls, v, field):
        if field.name == 'latitude' and not (37.0 <= v <= 45.5):
            raise ValueError("Latitude O'zbekiston chegaralarida bo'lishi kerak")
        if field.name == 'longitude' and not (56.0 <= v <= 73.2):
            raise ValueError("Longitude O'zbekiston chegaralarida bo'lishi kerak")
        return v


class DentistScheduleUpdateSchema(BaseModel):
    schedule: Dict[str, Dict[str, any]] = Field(..., description="Jadval (hafta kunlari)")
    
    @validator('schedule')
    def validate_schedule(cls, v):
        if not isinstance(v, dict):
            raise ValueError("Jadval dict formatida bo'lishi kerak")
        
        valid_days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        
        for day, schedule in v.items():
            if day not in valid_days:
                raise ValueError(f"Noto'g'ri kun: {day}")
            
            if not isinstance(schedule, dict):
                raise ValueError(f"Kun jadvali dict formatida bo'lishi kerak: {day}")
            
            if 'is_working' in schedule and not isinstance(schedule['is_working'], bool):
                raise ValueError(f"is_working boolean bo'lishi kerak: {day}")
            
            if schedule.get('is_working', True):
                if 'start' not in schedule or 'end' not in schedule:
                    raise ValueError(f"Ish kunida start va end vaqtlari kerak: {day}")
                
                try:
                    start_hour = int(schedule['start'])
                    end_hour = int(schedule['end'])
                    
                    if not (0 <= start_hour <= 23) or not (0 <= end_hour <= 23):
                        raise ValueError(f"Vaqt 0-23 orasida bo'lishi kerak: {day}")
                    
                    if start_hour >= end_hour:
                        raise ValueError(f"Boshlanish vaqti tugash vaqtidan kichik bo'lishi kerak: {day}")
                        
                except (ValueError, TypeError):
                    raise ValueError(f"Vaqt raqam formatida bo'lishi kerak: {day}")
        
        return v


class DentistResponseSchema(BaseResponseSchema):
    telegram_id: int
    first_name: str
    last_name: str
    username: Optional[str]
    phone_number: str
    specialization: DentistTypeEnum
    experience_years: int
    clinic_name: str
    clinic_address: str
    latitude: float
    longitude: float
    region: str
    district: str
    working_hours: WorkingHoursEnum
    status: DentistStatusEnum
    rating: float = 0.0
    review_count: int = 0
    is_available: bool = True
    bio: Optional[str]
    services: Optional[List[str]]
    schedule: Optional[Dict[str, Dict[str, any]]]
    profile_image_id: Optional[str]
    
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
    
    @property
    def display_name(self) -> str:
        if self.username:
            return f"Dr. {self.full_name} (@{self.username})"
        return f"Dr. {self.full_name}"


class DentistSearchSchema(BaseModel):
    region: Optional[str] = Field(None, description="Viloyat")
    district: Optional[str] = Field(None, description="Tuman")
    specialization: Optional[DentistTypeEnum] = Field(None, description="Mutaxassislik")
    working_hours: Optional[WorkingHoursEnum] = Field(None, description="Ish vaqti")
    latitude: Optional[float] = Field(None, description="Foydalanuvchi kenglik")
    longitude: Optional[float] = Field(None, description="Foydalanuvchi uzunlik")
    radius_km: int = Field(default=10, ge=1, le=50, description="Qidiruv radiusi (km)")
    min_rating: float = Field(default=0.0, ge=0, le=5, description="Minimal reyting")
    has_available_slots: bool = Field(default=False, description="Bo'sh vaqtlari bor")


class DentistSearchResponseSchema(BaseModel):
    dentists: List[DentistResponseSchema]
    total: int
    page: int
    per_page: int
    search_params: DentistSearchSchema


class DentistProfileSchema(BaseModel):
    telegram_id: int
    full_name: str
    display_name: str
    phone_number: str
    specialization_display: str
    experience_years: int
    clinic_name: str
    clinic_address: str
    location_text: str
    working_hours_display: str
    status_display: str
    rating: float
    review_count: int
    bio: Optional[str]
    services: List[str]
    registration_date: datetime
    is_available: bool


class DentistStatisticsSchema(BaseModel):
    total_dentists: int
    approved_dentists: int
    pending_dentists: int
    rejected_dentists: int
    active_subscriptions: int
    approval_rate: float
    average_rating: float
    total_appointments: int
    total_reviews: int


class DentistApprovalSchema(BaseModel):
    dentist_id: int
    approved: bool
    admin_id: int
    reason: Optional[str] = Field(None, description="Rad etish sababi")
    notes: Optional[str] = Field(None, description="Qo'shimcha eslatmalar")