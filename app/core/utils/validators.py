import re
import phonenumbers
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from .constants import Patterns, Limits

class ValidationError(Exception):
    pass

class PhoneValidator:
    @staticmethod
    def validate_uzbek_phone(phone: str) -> bool:
        if not phone:
            return False
        
        # Remove all non-digit characters
        clean_phone = re.sub(r'\D', '', phone)
        
        # Check if it matches Uzbek phone pattern
        if clean_phone.startswith('998'):
            return len(clean_phone) == 12
        elif len(clean_phone) == 9:
            return clean_phone.startswith(('90', '91', '93', '94', '95', '97', '98', '99'))
        
        return False

    @staticmethod
    def format_uzbek_phone(phone: str) -> Optional[str]:
        if not PhoneValidator.validate_uzbek_phone(phone):
            return None
        
        clean_phone = re.sub(r'\D', '', phone)
        
        if clean_phone.startswith('998'):
            return f"+{clean_phone}"
        else:
            return f"+998{clean_phone}"

    @staticmethod
    def validate_international_phone(phone: str) -> bool:
        try:
            parsed = phonenumbers.parse(phone, None)
            return phonenumbers.is_valid_number(parsed)
        except:
            return False

class LocationValidator:
    @staticmethod
    def validate_coordinates(latitude: float, longitude: float) -> bool:
        return (-90 <= latitude <= 90) and (-180 <= longitude <= 180)
    
    @staticmethod
    def validate_uzbekistan_coordinates(latitude: float, longitude: float) -> bool:
        # Uzbekistan approximate bounds
        return (37.0 <= latitude <= 45.5) and (56.0 <= longitude <= 73.2)

class DateTimeValidator:
    @staticmethod
    def validate_future_datetime(dt: datetime, min_hours_ahead: int = 1) -> bool:
        if not dt:
            return False
        
        min_time = datetime.utcnow() + timedelta(hours=min_hours_ahead)
        return dt > min_time

    @staticmethod
    def validate_business_hours(dt: datetime) -> bool:
        # Check if datetime is within business hours (8 AM - 10 PM)
        hour = dt.hour
        return 8 <= hour <= 22

    @staticmethod
    def validate_appointment_time(dt: datetime) -> Dict[str, Any]:
        errors = []
        
        if not DateTimeValidator.validate_future_datetime(dt):
            errors.append("Appointment must be at least 1 hour in the future")
        
        if not DateTimeValidator.validate_business_hours(dt):
            errors.append("Appointment must be within business hours (8 AM - 10 PM)")
        
        # Check if it's not on Sunday
        if dt.weekday() == 6:  # Sunday
            errors.append("Appointments not available on Sundays")
        
        return {
            "is_valid": len(errors) == 0,
            "errors": errors
        }

class TextValidator:
    @staticmethod
    def validate_length(text: str, min_length: int = 0, max_length: int = None) -> bool:
        if not text:
            return min_length == 0
        
        text_len = len(text.strip())
        if text_len < min_length:
            return False
        
        if max_length and text_len > max_length:
            return False
        
        return True

    @staticmethod
    def validate_name(name: str) -> bool:
        if not name or not name.strip():
            return False
        
        # Check length (2-50 characters)
        if not TextValidator.validate_length(name, 2, 50):
            return False
        
        # Check if contains only letters, spaces, apostrophes, and hyphens
        pattern = r"^[a-zA-Zа-яё\s'\-]+$"
        return bool(re.match(pattern, name.strip()))

    @staticmethod
    def validate_clinic_name(name: str) -> bool:
        if not name or not name.strip():
            return False
        
        return TextValidator.validate_length(name, 2, 100)

    @staticmethod
    def validate_address(address: str) -> bool:
        if not address or not address.strip():
            return False
        
        return TextValidator.validate_length(address, 5, 200)

class RatingValidator:
    @staticmethod
    def validate_rating(rating: int) -> bool:
        return 1 <= rating <= 5

    @staticmethod
    def validate_detailed_ratings(ratings: Dict[str, int]) -> Dict[str, Any]:
        errors = []
        valid_keys = ['service_quality', 'professionalism', 'communication', 'cleanliness', 'value_for_money']
        
        for key, value in ratings.items():
            if key not in valid_keys:
                errors.append(f"Invalid rating key: {key}")
                continue
            
            if not RatingValidator.validate_rating(value):
                errors.append(f"Invalid rating value for {key}: must be 1-5")
        
        return {
            "is_valid": len(errors) == 0,
            "errors": errors
        }

class FileValidator:
    @staticmethod
    def validate_file_size(file_size: int, max_size: int) -> bool:
        return file_size <= max_size

    @staticmethod
    def validate_image_file(file_name: str, file_size: int) -> Dict[str, Any]:
        errors = []
        
        # Check file extension
        if not file_name:
            errors.append("File name is required")
        else:
            ext = file_name.split('.')[-1].lower()
            if ext not in ['jpg', 'jpeg', 'png', 'gif']:
                errors.append("Invalid file format. Only JPG, PNG, GIF allowed")
        
        # Check file size (5MB limit)
        if not FileValidator.validate_file_size(file_size, Limits.MAX_PHOTO_SIZE):
            errors.append("File size too large. Maximum 5MB allowed")
        
        return {
            "is_valid": len(errors) == 0,
            "errors": errors
        }

class BusinessValidator:
    @staticmethod
    def validate_experience_years(years: int) -> bool:
        return 0 <= years <= 50

    @staticmethod
    def validate_appointment_duration(minutes: int) -> bool:
        return minutes in [30, 60, 90, 120]  # Common appointment durations

    @staticmethod
    def validate_price(price: float) -> bool:
        return 0 <= price <= 10000000  # Up to 10M UZS

    @staticmethod
    def validate_working_hours(start_hour: int, end_hour: int) -> Dict[str, Any]:
        errors = []
        
        if not (0 <= start_hour <= 23):
            errors.append("Start hour must be between 0-23")
        
        if not (0 <= end_hour <= 23):
            errors.append("End hour must be between 0-23")
        
        if start_hour >= end_hour:
            errors.append("Start hour must be less than end hour")
        
        return {
            "is_valid": len(errors) == 0,
            "errors": errors
        }

class TelegramValidator:
    @staticmethod
    def validate_telegram_id(telegram_id: int) -> bool:
        return isinstance(telegram_id, int) and telegram_id > 0

    @staticmethod
    def validate_username(username: str) -> bool:
        if not username:
            return True  # Username is optional
        
        # Remove @ if present
        username = username.lstrip('@')
        
        # Check pattern
        pattern = r'^[a-zA-Z0-9_]{5,32}$'
        return bool(re.match(pattern, username))

    @staticmethod
    def validate_callback_data(data: str) -> bool:
        return len(data) <= Limits.CALLBACK_DATA_LENGTH

def validate_user_registration(data: Dict[str, Any]) -> Dict[str, Any]:
    errors = []
    
    # Validate required fields
    if not data.get('telegram_id'):
        errors.append("Telegram ID is required")
    elif not TelegramValidator.validate_telegram_id(data['telegram_id']):
        errors.append("Invalid Telegram ID")
    
    if not data.get('first_name'):
        errors.append("First name is required")
    elif not TextValidator.validate_name(data['first_name']):
        errors.append("Invalid first name format")
    
    # Validate optional fields
    if data.get('phone_number') and not PhoneValidator.validate_uzbek_phone(data['phone_number']):
        errors.append("Invalid phone number format")
    
    if data.get('username') and not TelegramValidator.validate_username(data['username']):
        errors.append("Invalid username format")
    
    return {
        "is_valid": len(errors) == 0,
        "errors": errors
    }

def validate_dentist_registration(data: Dict[str, Any]) -> Dict[str, Any]:
    errors = []
    
    # Basic user validation first
    user_validation = validate_user_registration(data)
    errors.extend(user_validation['errors'])
    
    # Dentist-specific validation
    if not data.get('last_name'):
        errors.append("Last name is required")
    elif not TextValidator.validate_name(data['last_name']):
        errors.append("Invalid last name format")
    
    if not data.get('clinic_name'):
        errors.append("Clinic name is required")
    elif not TextValidator.validate_clinic_name(data['clinic_name']):
        errors.append("Invalid clinic name format")
    
    if not data.get('clinic_address'):
        errors.append("Clinic address is required")
    elif not TextValidator.validate_address(data['clinic_address']):
        errors.append("Invalid clinic address format")
    
    if not data.get('experience_years'):
        errors.append("Experience years is required")
    elif not BusinessValidator.validate_experience_years(data['experience_years']):
        errors.append("Invalid experience years")
    
    # Location validation
    lat, lng = data.get('latitude'), data.get('longitude')
    if not lat or not lng:
        errors.append("Location coordinates are required")
    elif not LocationValidator.validate_coordinates(lat, lng):
        errors.append("Invalid coordinates")
    
    return {
        "is_valid": len(errors) == 0,
        "errors": errors
    }