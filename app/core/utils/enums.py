from enum import Enum, IntEnum

class GenderEnum(Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"

class UserStateEnum(Enum):
    # User states
    IDLE = "idle"
    AWAITING_LANGUAGE = "awaiting_language"
    AWAITING_NAME = "awaiting_name"
    AWAITING_PHONE = "awaiting_phone"
    AWAITING_LOCATION = "awaiting_location"
    AWAITING_REGION = "awaiting_region"
    SELECTING_DENTIST_TYPE = "selecting_dentist_type"
    SELECTING_DENTIST = "selecting_dentist"
    BOOKING_APPOINTMENT = "booking_appointment"
    AWAITING_PATIENT_INFO = "awaiting_patient_info"
    AWAITING_COMPLAINT = "awaiting_complaint"
    AWAITING_REVIEW = "awaiting_review"
    EDITING_PROFILE = "editing_profile"
    
    # Dentist registration states
    DENTIST_REGISTRATION = "dentist_registration"
    DENTIST_AWAITING_NAME = "dentist_awaiting_name"
    DENTIST_AWAITING_PHONE = "dentist_awaiting_phone"
    DENTIST_AWAITING_SPECIALIZATION = "dentist_awaiting_specialization"
    DENTIST_AWAITING_EXPERIENCE = "dentist_awaiting_experience"
    DENTIST_AWAITING_CLINIC_NAME = "dentist_awaiting_clinic_name"
    DENTIST_AWAITING_CLINIC_ADDRESS = "dentist_awaiting_clinic_address"
    DENTIST_AWAITING_LOCATION = "dentist_awaiting_location"
    DENTIST_AWAITING_WORKING_HOURS = "dentist_awaiting_working_hours"
    DENTIST_AWAITING_SCHEDULE = "dentist_awaiting_schedule"
    DENTIST_AWAITING_SERVICES = "dentist_awaiting_services"

class DentistStateEnum(Enum):
    IDLE = "idle"
    REGISTRATION = "registration"
    AWAITING_CLINIC_INFO = "awaiting_clinic_info"
    AWAITING_LOCATION = "awaiting_location"
    AWAITING_EXPERIENCE = "awaiting_experience"
    AWAITING_PROFILE_PHOTO = "awaiting_profile_photo"
    EDITING_SCHEDULE = "editing_schedule"
    EDITING_SERVICES = "editing_services"
    VIEWING_APPOINTMENTS = "viewing_appointments"

class AdminStateEnum(Enum):
    IDLE = "idle"
    VIEWING_DENTIST_APPLICATIONS = "viewing_dentist_applications"
    VIEWING_USER_LIST = "viewing_user_list"
    VIEWING_APPOINTMENTS = "viewing_appointments"
    CREATING_BROADCAST = "creating_broadcast"
    VIEWING_STATISTICS = "viewing_statistics"
    MANAGING_PAYMENTS = "managing_payments"

class PaymentGatewayEnum(Enum):
    CLICK = "click"
    PAYME = "payme"
    UZCARD = "uzcard"
    HUMO = "humo"

class AppointmentReminderEnum(Enum):
    REMINDER_24H = "24h"
    REMINDER_1H = "1h"
    REMINDER_15M = "15m"

class SearchFilterEnum(Enum):
    ALL = "all"
    NEARBY = "nearby" 
    REGION = "region"
    RATING = "rating"
    AVAILABILITY = "availability"
    WORKING_HOURS = "working_hours"

class SortOrderEnum(Enum):
    ASC = "asc"
    DESC = "desc"

class ResponseStatusEnum(IntEnum):
    SUCCESS = 200
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    INTERNAL_ERROR = 500

class MessageTypeEnum(Enum):
    TEXT = "text"
    PHOTO = "photo"
    DOCUMENT = "document" 
    LOCATION = "location"
    CONTACT = "contact"
    VOICE = "voice"
    VIDEO_NOTE = "video_note"

class LocationTypeEnum(Enum):
    GPS = "gps"
    MANUAL = "manual"
    REGION_DISTRICT = "region_district"

class SubscriptionStatusEnum(Enum):
    TRIAL = "trial"
    ACTIVE = "active"
    EXPIRED = "expired"
    SUSPENDED = "suspended"
    CANCELLED = "cancelled"

class BroadcastTypeEnum(Enum):
    ALL_USERS = "all_users"
    ALL_DENTISTS = "all_dentists"
    ACTIVE_USERS = "active_users"
    SPECIFIC_REGION = "specific_region"
    PREMIUM_DENTISTS = "premium_dentists"

class ExportFormatEnum(Enum):
    CSV = "csv"
    EXCEL = "xlsx"
    PDF = "pdf"
    JSON = "json"

class StatisticsPeriodEnum(Enum):
    TODAY = "today"
    YESTERDAY = "yesterday"
    LAST_7_DAYS = "last_7_days"
    LAST_30_DAYS = "last_30_days"
    THIS_MONTH = "this_month"
    LAST_MONTH = "last_month"
    CUSTOM = "custom"