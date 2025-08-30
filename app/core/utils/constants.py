from enum import Enum

# Bot commands
class Commands:
    START = "start"
    HELP = "help"
    PROFILE = "profile"
    APPOINTMENTS = "appointments"
    SETTINGS = "settings"
    CANCEL = "cancel"

# Callback data prefixes
class CallbackPrefix:
    DENTIST_SELECT = "dentist_"
    APPOINTMENT_BOOK = "book_"
    APPOINTMENT_CANCEL = "cancel_apt_"
    APPOINTMENT_CONFIRM = "confirm_apt_"
    REVIEW_RATE = "rate_"
    LANGUAGE_SELECT = "lang_"
    REGION_SELECT = "region_"
    DISTRICT_SELECT = "district_"
    DENTIST_TYPE_SELECT = "dtype_"
    WORKING_HOURS_SELECT = "hours_"
    
    # Admin callbacks
    ADMIN_APPROVE_DENTIST = "admin_approve_"
    ADMIN_REJECT_DENTIST = "admin_reject_"
    ADMIN_VIEW_USER = "admin_user_"
    ADMIN_VIEW_APPOINTMENT = "admin_apt_"

# Message limits
class Limits:
    MESSAGE_LENGTH = 4096
    CAPTION_LENGTH = 1024
    CALLBACK_DATA_LENGTH = 64
    INLINE_KEYBOARD_BUTTONS = 100
    
    # Business limits
    MAX_APPOINTMENTS_PER_DAY = 20
    MAX_REVIEWS_PER_USER = 10
    MAX_RADIUS_KM = 50
    MIN_RADIUS_KM = 1
    
    # File limits
    MAX_PHOTO_SIZE = 5 * 1024 * 1024  # 5MB
    MAX_DOCUMENT_SIZE = 50 * 1024 * 1024  # 50MB

# Time constants (in seconds)
class TimeConstants:
    MINUTE = 60
    HOUR = 60 * 60
    DAY = 24 * 60 * 60
    WEEK = 7 * 24 * 60 * 60
    MONTH = 30 * 24 * 60 * 60
    
    # Reminder times
    REMINDER_24H = 24 * HOUR
    REMINDER_1H = 1 * HOUR
    
    # Cache expiry
    CACHE_SHORT = 5 * MINUTE
    CACHE_MEDIUM = 30 * MINUTE
    CACHE_LONG = 2 * HOUR

# Default values
class Defaults:
    LANGUAGE = "uz"
    SEARCH_RADIUS = 10  # km
    APPOINTMENT_DURATION = 60  # minutes
    PAGE_SIZE = 10
    SUBSCRIPTION_MONTHS = 1
    RATING_DEFAULT = 0.0
    
    # Payment amounts (UZS)
    SUBSCRIPTION_PRICE = 150000  # 150k UZS per month

# Regex patterns
class Patterns:
    PHONE_UZ = r"^(\+998|998)?[0-9]{9}$"
    TELEGRAM_USERNAME = r"^@[a-zA-Z0-9_]{5,32}$"
    EMAIL = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"

# File types
class FileTypes:
    IMAGES = ['jpg', 'jpeg', 'png', 'gif', 'webp']
    DOCUMENTS = ['pdf', 'doc', 'docx', 'txt']
    ALLOWED_PROFILE_IMAGES = ['jpg', 'jpeg', 'png']

# Status messages
class StatusMessages:
    PROCESSING = "⏳ Jarayon davom etmoqda..."
    SUCCESS = "✅ Muvaffaqiyatli bajarildi!"
    ERROR = "❌ Xatolik yuz berdi"
    CANCELLED = "🚫 Bekor qilindi"
    NOT_FOUND = "🔍 Topilmadi"
    ACCESS_DENIED = "🚫 Ruxsat berilmagan"
    
# Emojis
class Emojis:
    # Main actions
    SEARCH = "🔍"
    BOOK = "📅"
    PROFILE = "👤"
    SETTINGS = "⚙️"
    HELP = "❓"
    
    # Status
    PENDING = "🟡"
    CONFIRMED = "🟢"
    CANCELLED = "🔴"
    COMPLETED = "✅"
    
    # Types
    DENTIST = "🦷"
    APPOINTMENT = "📅"
    REVIEW = "⭐"
    PAYMENT = "💰"
    LOCATION = "📍"
    PHONE = "📞"
    
    # Special
    WARNING = "⚠️"
    INFO = "ℹ️"
    SUCCESS = "✅"
    ERROR = "❌"
    LOADING = "⏳"
    NOT_FOUND = "🔍❌"
    
    # Dentist types
    DENTIST_ALL = "🦷"
    DENTIST_MEN = "👨‍⚕️"
    DENTIST_WOMEN = "👩‍⚕️"
    DENTIST_CHILDREN = "👶"
    
    # Ratings
    STAR = "⭐"
    STAR_EMPTY = "☆"

# Cache keys
class CacheKeys:
    USER_STATE = "user_state:{}"
    USER_DATA = "user_data:{}"
    DENTIST_DATA = "dentist_data:{}"
    SEARCH_RESULTS = "search:{}"
    APPOINTMENT_DATA = "apt_data:{}"
    
    # Admin cache
    ADMIN_SESSION = "admin_session:{}"
    STATISTICS = "stats:{}"

# Error codes
class ErrorCodes:
    # General
    UNKNOWN_ERROR = "ERR_UNKNOWN"
    INVALID_INPUT = "ERR_INVALID_INPUT"
    ACCESS_DENIED = "ERR_ACCESS_DENIED"
    
    # User errors
    USER_NOT_FOUND = "ERR_USER_NOT_FOUND"
    USER_ALREADY_EXISTS = "ERR_USER_EXISTS"
    
    # Dentist errors
    DENTIST_NOT_FOUND = "ERR_DENTIST_NOT_FOUND"
    DENTIST_NOT_APPROVED = "ERR_DENTIST_NOT_APPROVED"
    SUBSCRIPTION_EXPIRED = "ERR_SUBSCRIPTION_EXPIRED"
    
    # Appointment errors
    APPOINTMENT_NOT_FOUND = "ERR_APT_NOT_FOUND"
    TIME_SLOT_TAKEN = "ERR_TIME_TAKEN"
    APPOINTMENT_PAST_DUE = "ERR_APT_PAST_DUE"
    
    # Payment errors
    PAYMENT_FAILED = "ERR_PAYMENT_FAILED"
    INSUFFICIENT_FUNDS = "ERR_INSUFFICIENT_FUNDS"
    
    # System errors
    DATABASE_ERROR = "ERR_DATABASE"
    EXTERNAL_API_ERROR = "ERR_EXTERNAL_API"

# System roles
class Roles:
    USER = "user"
    DENTIST = "dentist"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"

# Languages
class Languages:
    UZBEK = "uz"
    RUSSIAN = "ru"
    
    CHOICES = [
        (UZBEK, "O'zbek"),
        (RUSSIAN, "Русский")
    ]

# Working hours
class WorkingHours:
    MORNING_START = 8
    MORNING_END = 12
    AFTERNOON_START = 13
    AFTERNOON_END = 18
    EVENING_START = 19
    EVENING_END = 22

# Priority levels
class Priority:
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    URGENT = 4