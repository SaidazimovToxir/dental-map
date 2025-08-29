"""
Dental Map Bot - Asosiy sozlamalar fayli
"""
from typing import Optional, List
from pydantic_settings import BaseSettings
from pydantic import Field, validator
import os
from pathlib import Path


class Settings(BaseSettings):
    """Asosiy sozlamalar klassi"""

    # Asosiy sozlamalar
    debug: bool = Field(default=True, env="DEBUG")
    environment: str = Field(default="development", env="ENVIRONMENT")
    secret_key: str = Field(..., env="SECRET_KEY")
    timezone: str = Field(default="Asia/Tashkent", env="TIMEZONE")

    # Database sozlamalari
    database_url: str = Field(..., env="DATABASE_URL")
    db_host: str = Field(default="localhost", env="DB_HOST")
    db_port: int = Field(default=5432, env="DB_PORT")
    db_name: str = Field(..., env="DB_NAME")
    db_user: str = Field(..., env="DB_USER")
    db_password: str = Field(..., env="DB_PASSWORD")
    db_pool_size: int = Field(default=10, env="DB_POOL_SIZE")
    db_max_overflow: int = Field(default=20, env="DB_MAX_OVERFLOW")
    db_pool_timeout: int = Field(default=30, env="DB_POOL_TIMEOUT")

    # Redis sozlamalari
    redis_url: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    redis_host: str = Field(default="localhost", env="REDIS_HOST")
    redis_port: int = Field(default=6379, env="REDIS_PORT")
    redis_db: int = Field(default=0, env="REDIS_DB")
    redis_password: Optional[str] = Field(default=None, env="REDIS_PASSWORD")
    redis_max_connections: int = Field(default=10, env="REDIS_MAX_CONNECTIONS")
    redis_socket_timeout: int = Field(default=5, env="REDIS_SOCKET_TIMEOUT")

    # Telegram bot sozlamalari
    bot_token: str = Field(..., env="BOT_TOKEN")
    webhook_url: Optional[str] = Field(default=None, env="WEBHOOK_URL")
    super_admin_id: int = Field(..., env="SUPER_ADMIN_ID")
    super_admin_username: Optional[str] = Field(default=None, env="SUPER_ADMIN_USERNAME")
    monitoring_group_id: int = Field(..., env="MONITORING_GROUP_ID")
    rate_limit_messages_per_minute: int = Field(default=20, env="RATE_LIMIT_MESSAGES_PER_MINUTE")
    rate_limit_registration_per_hour: int = Field(default=5, env="RATE_LIMIT_REGISTRATION_PER_HOUR")

    # To'lov tizimi sozlamalari
    click_service_id: Optional[str] = Field(default=None, env="CLICK_SERVICE_ID")
    click_merchant_id: Optional[str] = Field(default=None, env="CLICK_MERCHANT_ID")
    click_secret_key: Optional[str] = Field(default=None, env="CLICK_SECRET_KEY")
    payme_merchant_id: Optional[str] = Field(default=None, env="PAYME_MERCHANT_ID")
    payme_secret_key: Optional[str] = Field(default=None, env="PAYME_SECRET_KEY")
    payme_endpoint: str = Field(default="https://checkout.paycom.uz", env="PAYME_ENDPOINT")
    check_merchant_id: Optional[str] = Field(default=None, env="CHECK_MERCHANT_ID")
    check_secret_key: Optional[str] = Field(default=None, env="CHECK_SECRET_KEY")
    payment_currency: str = Field(default="UZS", env="PAYMENT_CURRENCY")

    # Fayl saqlash sozlamalari
    upload_dir: str = Field(default="uploads/", env="UPLOAD_DIR")
    max_file_size: int = Field(default=5242880, env="MAX_FILE_SIZE")  # 5MB
    allowed_image_types: str = Field(default="jpg,jpeg,png,gif", env="ALLOWED_IMAGE_TYPES")

    # Lokatsiya sozlamalari
    default_radius_km: int = Field(default=10, env="DEFAULT_RADIUS_KM")
    max_radius_km: int = Field(default=50, env="MAX_RADIUS_KM")

    # Bildirishnoma sozlamalari
    reminder_24h_enabled: bool = Field(default=True, env="REMINDER_24H_ENABLED")
    reminder_1h_enabled: bool = Field(default=True, env="REMINDER_1H_ENABLED")
    payment_reminder_days: int = Field(default=3, env="PAYMENT_REMINDER_DAYS")

    # Logging sozlamalari
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file_path: str = Field(default="logs/bot.log", env="LOG_FILE_PATH")
    log_max_size: int = Field(default=10485760, env="LOG_MAX_SIZE")  # 10MB
    log_backup_count: int = Field(default=5, env="LOG_BACKUP_COUNT")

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
            Path(self.upload_dir),
            Path(self.log_file_path).parent,
            Path("logs"),
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

    @property
    def allowed_image_types_list(self) -> List[str]:
        """Allowed image types as a list"""
        return [t.strip().lower() for t in self.allowed_image_types.split(',')]

    # Database settings property
    @property
    def database(self):
        """Database sozlamalari"""
        return type('DatabaseSettings', (), {
            'url': self.database_url,
            'host': self.db_host,
            'port': self.db_port,
            'name': self.db_name,
            'user': self.db_user,
            'password': self.db_password,
            'pool_size': self.db_pool_size,
            'max_overflow': self.db_max_overflow,
            'pool_timeout': self.db_pool_timeout,
        })()

    # Redis settings property
    @property
    def redis(self):
        """Redis sozlamalari"""
        return type('RedisSettings', (), {
            'url': self.redis_url,
            'host': self.redis_host,
            'port': self.redis_port,
            'db': self.redis_db,
            'password': self.redis_password,
            'max_connections': self.redis_max_connections,
            'socket_timeout': self.redis_socket_timeout,
        })()

    # Telegram settings property
    @property
    def telegram(self):
        """Telegram sozlamalari"""
        return type('TelegramSettings', (), {
            'bot_token': self.bot_token,
            'webhook_url': self.webhook_url,
            'super_admin_id': self.super_admin_id,
            'super_admin_username': self.super_admin_username,
            'monitoring_group_id': self.monitoring_group_id,
            'rate_limit_messages_per_minute': self.rate_limit_messages_per_minute,
            'rate_limit_registration_per_hour': self.rate_limit_registration_per_hour,
        })()

    # Payment settings property
    @property
    def payment(self):
        """To'lov sozlamalari"""
        return type('PaymentSettings', (), {
            'click_service_id': self.click_service_id,
            'click_merchant_id': self.click_merchant_id,
            'click_secret_key': self.click_secret_key,
            'payme_merchant_id': self.payme_merchant_id,
            'payme_secret_key': self.payme_secret_key,
            'payme_endpoint': self.payme_endpoint,
            'check_merchant_id': self.check_merchant_id,
            'check_secret_key': self.check_secret_key,
            'currency': self.payment_currency,
        })()

    # File storage settings property
    @property
    def file_storage(self):
        """Fayl saqlash sozlamalari"""
        return type('FileStorageSettings', (), {
            'upload_dir': self.upload_dir,
            'max_file_size': self.max_file_size,
            'allowed_image_types': self.allowed_image_types_list,
        })()

    # Location settings property
    @property
    def location(self):
        """Lokatsiya sozlamalari"""
        return type('LocationSettings', (), {
            'default_radius_km': self.default_radius_km,
            'max_radius_km': self.max_radius_km,
        })()

    # Notification settings property
    @property
    def notification(self):
        """Bildirishnoma sozlamalari"""
        return type('NotificationSettings', (), {
            'reminder_24h_enabled': self.reminder_24h_enabled,
            'reminder_1h_enabled': self.reminder_1h_enabled,
            'payment_reminder_days': self.payment_reminder_days,
        })()

    # Logging settings property
    @property
    def logging(self):
        """Logging sozlamalari"""
        return type('LoggingSettings', (), {
            'level': self.log_level,
            'file_path': self.log_file_path,
            'max_size': self.log_max_size,
            'backup_count': self.log_backup_count,
        })()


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