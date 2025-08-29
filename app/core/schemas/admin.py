from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, List
from datetime import datetime
from .base import BaseResponseSchema
from app.core.models.admin import AdminRoleEnum


class AdminCreateSchema(BaseModel):
    telegram_id: int = Field(..., gt=0, description="Telegram user ID")
    first_name: str = Field(..., min_length=1, max_length=100, description="Ism")
    last_name: Optional[str] = Field(None, max_length=100, description="Familiya")
    username: Optional[str] = Field(None, max_length=100, description="Telegram username")
    phone_number: Optional[str] = Field(None, description="Telefon raqam")
    role: AdminRoleEnum = Field(default=AdminRoleEnum.MODERATOR, description="Admin roli")
    language: str = Field(default="uz", description="Interface tili")
    created_by: Optional[int] = Field(None, description="Kim tomonidan yaratilgan")
    
    @validator('phone_number')
    def validate_phone(cls, v):
        if v:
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


class AdminUpdateSchema(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    username: Optional[str] = Field(None, max_length=100)
    phone_number: Optional[str] = Field(None)
    role: Optional[AdminRoleEnum] = Field(None)
    language: Optional[str] = Field(None)
    bio: Optional[str] = Field(None)
    notification_enabled: Optional[bool] = Field(None)
    
    @validator('phone_number')
    def validate_phone(cls, v):
        if v:
            import re
            if not re.match(r'^(\+998|998)?[0-9]{9}$', v):
                raise ValueError("Noto'g'ri telefon raqam formati")
        return v


class AdminPermissionsUpdateSchema(BaseModel):
    can_manage_users: Optional[bool] = Field(None)
    can_manage_dentists: Optional[bool] = Field(None)
    can_manage_appointments: Optional[bool] = Field(None)
    can_manage_payments: Optional[bool] = Field(None)
    can_view_statistics: Optional[bool] = Field(None)
    can_export_data: Optional[bool] = Field(None)
    can_send_broadcasts: Optional[bool] = Field(None)
    can_moderate_reviews: Optional[bool] = Field(None)


class AdminResponseSchema(BaseResponseSchema):
    telegram_id: int
    first_name: str
    last_name: Optional[str]
    username: Optional[str]
    phone_number: Optional[str]
    role: AdminRoleEnum
    is_super_admin: bool
    language: str
    
    # Permissions
    can_manage_users: bool
    can_manage_dentists: bool
    can_manage_appointments: bool
    can_manage_payments: bool
    can_view_statistics: bool
    can_export_data: bool
    can_send_broadcasts: bool
    can_moderate_reviews: bool
    
    # Activity
    last_login: Optional[datetime]
    last_activity: Optional[datetime]
    login_count: int
    notification_enabled: bool
    bio: Optional[str]
    created_by: Optional[int]
    
    @property
    def full_name(self) -> str:
        if self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.first_name
    
    @property
    def display_name(self) -> str:
        if self.username:
            return f"{self.full_name} (@{self.username})"
        return self.full_name


class AdminProfileSchema(BaseModel):
    telegram_id: int
    full_name: str
    display_name: str
    role: AdminRoleEnum
    role_display: str
    permissions: Dict[str, bool]
    last_login: Optional[datetime]
    last_activity: Optional[datetime]
    login_count: int
    created_at: datetime
    is_active: bool


class AdminStatisticsSchema(BaseModel):
    total_admins: int
    active_admins: int
    super_admins: int
    moderators: int


class AdminActivityLogSchema(BaseModel):
    admin_id: int
    admin_name: str
    action: str
    details: Optional[str]
    target_type: Optional[str]  # user, dentist, appointment, etc.
    target_id: Optional[int]
    timestamp: datetime
    ip_address: Optional[str]
    user_agent: Optional[str]


class AdminSearchSchema(BaseModel):
    query: Optional[str] = Field(None, description="Qidiruv so'zi")
    role: Optional[AdminRoleEnum] = Field(None, description="Admin roli")
    is_active: Optional[bool] = Field(None, description="Faollik holati")
    created_from: Optional[datetime] = Field(None, description="Yaratilgan sana (dan)")
    created_to: Optional[datetime] = Field(None, description="Yaratilgan sana (gacha)")


class AdminSearchResponseSchema(BaseModel):
    admins: List[AdminResponseSchema]
    total: int
    page: int
    per_page: int
    search_params: AdminSearchSchema