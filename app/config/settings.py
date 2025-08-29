"""
Dental Map Bot - Asosiy sozlamalar fayli
"""
from typing import Optional, List
from pydantic_settings import BaseSettings
from pydantic import Field, validator
import os
from pathlib import Path


class DatabaseSettings(BaseSettings):
    """Database sozlamalari"""
    
    url: str = Field(..., env="DATABASE_URL")
    host: str = Field(default="localhost", env="DB_HOST")
    port: int = Field(default=5432, env="DB_PORT")
    name: str = Field(..., env="DB_NAME")
    user: str = Field(..., env="DB_USER")
    password: str = Field(..., env="DB_PASSWORD")
    
    # Connection pool settings
    pool_size: int = Field(default=10, env="DB_POOL_SIZE")
    max_overflow: int = Field(default=20, env="DB_MAX_OVERFLOW")
    pool_timeout: int = Field(default=30, env="DB_POOL_TIMEOUT")
    
    class Config:
        env_prefix = "DB_"


class RedisSettings(BaseSettings):
    """Redis sozlamalari"""
    
    url: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    host: str = Field(default="localhost", env="REDIS_HOST")
    port: int = Field(default=6379, env="REDIS_PORT")
    db: int = Field(default=0, env="REDIS_DB")
    password: Optional[str] = Field(default=None, env="REDIS_PASSWORD")
    
    # Connection settings
    max_connections: int = Field(default=10, env="REDIS_MAX_CONNECTIONS")
    socket_timeout: int = Field(default=5, env="REDIS_SOCKET_TIMEOUT")
    
    class Config:
        env_prefix = "REDIS_"


class TelegramSettings(BaseSettings):
    """Telegram bot sozlamalari"""
    
    bot_token: str = Field(..., env="BOT_TOKEN")
    webhook_url: Optional[str] = Field(default=None, env="WEBHOOK_URL")
    
    # Admin sozlamalari
    super_admin_id: int = Field(..., env="SUPER_ADMIN_ID")
    super_admin_username: Optional[str] = Field(default=None, env="SUPER_ADMIN_USERNAME")
    monitoring_group_id: int = Field(..., env="MONITORING_GROUP_ID")
    
    # Rate limiting
    rate_limit_messages_per_minute: int = Field(default=20, env="RATE_LIMIT_MESSAGES_PER_MINUTE")
    rate_limit_registration_per_hour: int = Field(default=5, env="RATE_LIMIT_REGISTRATION_PER_HOUR")
    
    class Config:
        env_prefix = "TELEGRAM_"


class PaymentSettings(BaseSettings):
    """To'lov tizimi sozlamalari"""
    
    # Click sozlamalari
    click_service_id: Optional[str] = Field(default=None, env="CLICK_SERVICE_ID")
    click_merchant_id: Optional[str] = Field(default=None, env="CLICK_MERCHANT_ID")
    click_secret_key: Optional[str] = Field(default=None, env="CLICK_SECRET_KEY")
    
    # Payme sozlamalari
    payme_merchant_id: Optional[str] = Field(default=None, env="PAYME_MERCHANT_ID")
    payme_secret_key: Optional[str] = Field(default=None, env="PAYME_SECRET_KEY")
    payme_endpoint: str = Field(default="https://checkout.paycom.uz", env="PAYME_ENDPOINT")
    
    # Check sozlamalari
    check_merchant_id: Optional[str] = Field(default=None, env="CHECK_MERCHANT_ID")
    check_secret_key: Optional[str] = Field(default=None, env="CHECK_SECRET_KEY")
    
    # Umumiy to'lov sozlamalari
    currency: str = Field(default="UZS", env="PAYMENT_CURRENCY")
    
    class Config:
        env_prefix = "PAYMENT_"


class FileStorageSettings(BaseSettings):
    """Fayl saqlash sozlamalari"""
    
    upload_dir: str = Field(default="uploads/", env="UPLOAD_DIR")
    max_file_size: int = Field(default=5242880, env="MAX_FILE_SIZE")  # 5MB
    allowed_image_types: List[str] = Field(
        default=["jpg", "jpeg", "png", "gif"],
        env="ALLOWED_IMAGE_TYPES"
    )
    
    @validator('allowed_image_types', pre=True)
    def parse_image_types(cls, v):
        if isinstance(v, str):
            return [t.strip().lower() for t in v.split(',')]
        return v
    
    class Config:
        env_prefix = "FILE_"


class LocationSettings(BaseSettings):
    """Lokatsiya sozlamalari"""
    
    default_radius_km: int = Field(default=10, env="DEFAULT_RADIUS_KM")
    max_radius_km: int = Field(default=50, env="MAX_RADIUS_KM")
    
    class Config:
        env_prefix = "LOCATION_"


class NotificationSettings(BaseSettings):
    """Bildirishnoma sozlamalari"""
    
    reminder_24h_enabled: bool = Field(default=True, env="REMINDER_24H_ENABLED")
    reminder_1h_enabled: bool = Field(default=True, env="REMINDER_1H_ENABLED")
    payment_reminder_days: int = Field(default=3, env="PAYMENT_REMINDER_DAYS")
    
    class Config:
        env_prefix = "NOTIFICATION_"


class LoggingSettings(BaseSettings):
    """Logging sozlamalari"""
    
    level: str = Field(default="INFO", env="LOG_LEVEL")
    file_path: str = Field(default="logs/bot.log", env="LOG_FILE_PATH")
    max_size: int = Field(default=10485760, env="LOG_MAX_SIZE")  # 10MB
    backup_count: int = Field(default=5, env="LOG_BACKUP_COUNT")
    
    class Config:
        env_prefix = "LOG_"


class Settings(BaseSettings):
    """Asosiy sozlamalar klassi"""
    
    # Asosiy sozlamalar
    debug: bool = Field(default=True, env="DEBUG")
    environment: str = Field(default="development", env="ENVIRONMENT")
    secret_key: str = Field(..., env="SECRET_KEY")
    timezone: str = Field(default="Asia/Tashkent", env="TIMEZONE")
    
    # Ichki sozlamalar
    database: DatabaseSettings = DatabaseSettings()
    redis: RedisSettings = RedisSettings()
    telegram: TelegramSettings = TelegramSettings()
    payment: PaymentSettings = PaymentSettings()
    file_storage: FileStorageSettings = FileStorageSettings()
    location: LocationSettings = LocationSettings()
    notification: NotificationSettings = NotificationSettings()
    logging: LoggingSettings = LoggingSettings()
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._create_directories()
    
    def _create_directories(self):
        """Kerakli papkalarni yaratish"""
        directories = [
            Path(self.file_storage.upload_dir),
            Path(self.logging.file_path).parent,
            Path("logs"),
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()


# Muhit bo'yicha sozlamalar
def get_environment():
    """Joriy muhitni qaytarish"""
    return settings.environment


def is_production():
    """Production muhitida ekanligini tekshirish"""
    return settings.environment.lower() == "production"


def is_development():
    """Development muhitida ekanligini tekshirish"""
    return settings.environment.lower() == "development"


def is_debug():
    """Debug rejimida ekanligini tekshirish"""
    return settings.debug