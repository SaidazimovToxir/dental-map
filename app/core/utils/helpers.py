import math
import uuid
import hashlib
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from geopy.distance import geodesic
import re

def generate_unique_id() -> str:
    """Generate unique ID"""
    return str(uuid.uuid4())

def generate_short_id(length: int = 8) -> str:
    """Generate short unique ID"""
    return str(uuid.uuid4()).replace('-', '')[:length]

def hash_string(text: str) -> str:
    """Create SHA256 hash of string"""
    return hashlib.sha256(text.encode()).hexdigest()

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two coordinates in kilometers"""
    try:
        return geodesic((lat1, lon1), (lat2, lon2)).kilometers
    except:
        # Fallback to Haversine formula
        return haversine_distance(lat1, lon1, lat2, lon2)

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance using Haversine formula"""
    R = 6371  # Earth's radius in kilometers
    
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c

def format_phone_number(phone: str) -> str:
    """Format phone number to standard format"""
    if not phone:
        return ""
    
    # Remove all non-digit characters
    digits = re.sub(r'\D', '', phone)
    
    # Add +998 if not present
    if not digits.startswith('998'):
        if len(digits) == 9:
            digits = '998' + digits
    
    # Format as +998 XX XXX XX XX
    if len(digits) == 12 and digits.startswith('998'):
        return f"+{digits[:3]} {digits[3:5]} {digits[5:8]} {digits[8:10]} {digits[10:12]}"
    
    return phone

def format_datetime(dt: datetime, format_type: str = "full") -> str:
    """Format datetime to readable string"""
    if not dt:
        return ""
    
    formats = {
        "full": "%Y-%m-%d %H:%M",
        "date": "%Y-%m-%d", 
        "time": "%H:%M",
        "short": "%d.%m.%Y",
        "long": "%d %B %Y, %H:%M"
    }
    
    return dt.strftime(formats.get(format_type, formats["full"]))

def format_date(dt: datetime, format_type: str = "short") -> str:
    """Format date to readable string"""
    if not dt:
        return ""
    
    formats = {
        "short": "%d.%m.%Y",
        "long": "%d %B %Y",
        "iso": "%Y-%m-%d",
        "full": "%d %B %Y, %A"
    }
    
    return dt.strftime(formats.get(format_type, formats["short"]))

def format_time(dt: datetime, format_type: str = "24h") -> str:
    """Format time to readable string"""
    if not dt:
        return ""
    
    formats = {
        "24h": "%H:%M",
        "12h": "%I:%M %p",
        "short": "%H:%M",
        "full": "%H:%M:%S"
    }
    
    return dt.strftime(formats.get(format_type, formats["24h"]))

def format_duration(minutes: int) -> str:
    """Format duration in minutes to readable string"""
    if minutes < 60:
        return f"{minutes} daqiqa"
    
    hours = minutes // 60
    remaining_minutes = minutes % 60
    
    if remaining_minutes == 0:
        return f"{hours} soat"
    
    return f"{hours} soat {remaining_minutes} daqiqa"

def format_price(amount: float, currency: str = "UZS") -> str:
    """Format price with currency"""
    if currency == "UZS":
        return f"{amount:,.0f} so'm"
    return f"{amount:,.2f} {currency}"

def format_rating(rating: float, show_count: int = None) -> str:
    """Format rating with stars"""
    if rating == 0:
        return "Baho berilmagan"
    
    stars = "⭐" * int(rating) + "☆" * (5 - int(rating))
    rating_text = f"{stars} {rating:.1f}"
    
    if show_count:
        rating_text += f" ({show_count} ta sharh)"
    
    return rating_text

def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate text to specified length"""
    if not text:
        return ""
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix

def parse_callback_data(callback_data: str) -> Tuple[str, str]:
    """Parse callback data into action and parameter"""
    if "_" not in callback_data:
        return callback_data, ""
    
    parts = callback_data.split("_", 1)
    return parts[0], parts[1] if len(parts) > 1 else ""

def build_callback_data(action: str, parameter: str = "") -> str:
    """Build callback data from action and parameter"""
    if parameter:
        return f"{action}_{parameter}"
    return action

def paginate_list(items: List[Any], page: int = 1, per_page: int = 10) -> Dict[str, Any]:
    """Paginate a list of items"""
    total = len(items)
    total_pages = math.ceil(total / per_page) if total > 0 else 1
    
    start = (page - 1) * per_page
    end = start + per_page
    
    return {
        "items": items[start:end],
        "page": page,
        "per_page": per_page,
        "total": total,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_prev": page > 1
    }

def get_time_ago(dt: datetime) -> str:
    """Get human-readable time ago string"""
    if not dt:
        return ""
    
    now = datetime.utcnow()
    diff = now - dt
    
    seconds = diff.total_seconds()
    
    if seconds < 60:
        return "Hozirgina"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f"{minutes} daqiqa oldin"
    elif seconds < 86400:
        hours = int(seconds / 3600)
        return f"{hours} soat oldin"
    elif seconds < 2592000:  # 30 days
        days = int(seconds / 86400)
        return f"{days} kun oldin"
    else:
        months = int(seconds / 2592000)
        return f"{months} oy oldin"

def clean_text(text: str) -> str:
    """Clean text from unwanted characters"""
    if not text:
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text.strip())
    
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    
    return text

def extract_numbers(text: str) -> List[int]:
    """Extract all numbers from text"""
    return [int(match) for match in re.findall(r'\d+', text)]

def is_working_day(dt: datetime) -> bool:
    """Check if datetime is a working day (Monday-Saturday)"""
    return dt.weekday() < 6  # 0-5 are Monday-Saturday

def get_next_working_day(dt: datetime) -> datetime:
    """Get next working day from given datetime"""
    while dt.weekday() >= 6:  # Sunday
        dt += timedelta(days=1)
    return dt

def generate_appointment_slots(start_date: datetime, end_date: datetime, 
                             duration_minutes: int = 60, 
                             start_hour: int = 9, end_hour: int = 18) -> List[datetime]:
    """Generate available appointment time slots"""
    slots = []
    current_date = start_date.date()
    end_date = end_date.date()
    
    while current_date <= end_date:
        if is_working_day(datetime.combine(current_date, datetime.min.time())):
            current_time = datetime.combine(current_date, datetime.min.time().replace(hour=start_hour))
            day_end = datetime.combine(current_date, datetime.min.time().replace(hour=end_hour))
            
            while current_time < day_end:
                slots.append(current_time)
                current_time += timedelta(minutes=duration_minutes)
        
        current_date += timedelta(days=1)
    
    return slots

def filter_by_distance(items: List[Dict], user_lat: float, user_lon: float, 
                      max_distance: float = 10.0) -> List[Dict]:
    """Filter items by distance from user location"""
    filtered_items = []
    
    for item in items:
        if 'latitude' in item and 'longitude' in item:
            distance = calculate_distance(user_lat, user_lon, item['latitude'], item['longitude'])
            if distance <= max_distance:
                item['distance'] = distance
                filtered_items.append(item)
    
    # Sort by distance
    filtered_items.sort(key=lambda x: x['distance'])
    
    return filtered_items

def generate_search_radius_options() -> List[Tuple[int, str]]:
    """Generate search radius options for user selection"""
    return [
        (5, "5 km"),
        (10, "10 km"), 
        (15, "15 km"),
        (25, "25 km"),
        (50, "50 km")
    ]

def validate_working_hours(schedule: Dict[str, Dict]) -> bool:
    """Validate working hours schedule format"""
    required_days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']
    
    for day in required_days:
        if day not in schedule:
            continue
            
        day_schedule = schedule[day]
        if not isinstance(day_schedule, dict):
            return False
            
        if 'start' not in day_schedule or 'end' not in day_schedule:
            return False
            
        try:
            start_hour = int(day_schedule['start'])
            end_hour = int(day_schedule['end'])
            
            if not (0 <= start_hour <= 23 and 0 <= end_hour <= 23):
                return False
                
            if start_hour >= end_hour:
                return False
                
        except (ValueError, TypeError):
            return False
    
    return True

def format_working_hours(schedule: Dict[str, Dict], language: str = "uz") -> str:
    """Format working hours schedule to readable string"""
    if not schedule:
        return "Ish vaqti belgilanmagan" if language == "uz" else "График не установлен"
    
    days_uz = {
        'monday': 'Dushanba',
        'tuesday': 'Seshanba', 
        'wednesday': 'Chorshanba',
        'thursday': 'Payshanba',
        'friday': 'Juma',
        'saturday': 'Shanba',
        'sunday': 'Yakshanba'
    }
    
    days_ru = {
        'monday': 'Понедельник',
        'tuesday': 'Вторник',
        'wednesday': 'Среда', 
        'thursday': 'Четверг',
        'friday': 'Пятница',
        'saturday': 'Суббота',
        'sunday': 'Воскресенье'
    }
    
    days_dict = days_uz if language == "uz" else days_ru
    
    formatted_schedule = []
    for day, times in schedule.items():
        if times.get('is_working', True):
            day_name = days_dict.get(day, day.capitalize())
            start_time = f"{times['start']:02d}:00"
            end_time = f"{times['end']:02d}:00"
            formatted_schedule.append(f"{day_name}: {start_time}-{end_time}")
    
    return "\n".join(formatted_schedule)

def calculate_age_from_birth_date(birth_date: datetime) -> int:
    """Calculate age from birth date"""
    today = datetime.today()
    age = today.year - birth_date.year
    
    if today.month < birth_date.month or (today.month == birth_date.month and today.day < birth_date.day):
        age -= 1
        
    return age

def mask_phone_number(phone: str) -> str:
    """Mask phone number for privacy"""
    if not phone or len(phone) < 8:
        return phone
    
    return phone[:-4] + "****"

def generate_confirmation_code(length: int = 6) -> str:
    """Generate numeric confirmation code"""
    import random
    return ''.join([str(random.randint(0, 9)) for _ in range(length)])

def is_valid_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    return bool(re.match(pattern, email))

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe storage"""
    # Remove dangerous characters
    filename = re.sub(r'[^\w\s.-]', '', filename)
    filename = re.sub(r'[-\s]+', '-', filename)
    return filename.strip('.-')

def get_file_extension(filename: str) -> str:
    """Get file extension from filename"""
    return filename.split('.')[-1].lower() if '.' in filename else ""

def format_file_size(size_bytes: int) -> str:
    """Format file size in human readable format"""
    if size_bytes == 0:
        return "0B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)
    
    return f"{s} {size_names[i]}"

def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
    """Split list into chunks of specified size"""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]

def deep_merge_dicts(dict1: Dict, dict2: Dict) -> Dict:
    """Deep merge two dictionaries"""
    result = dict1.copy()
    
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge_dicts(result[key], value)
        else:
            result[key] = value
    
    return result

def get_uzbekistan_time() -> datetime:
    """Get current time in Uzbekistan timezone"""
    import pytz
    uzbek_tz = pytz.timezone('Asia/Tashkent')
    return datetime.now(uzbek_tz)

def is_business_hours() -> bool:
    """Check if current time is within business hours"""
    current_time = get_uzbekistan_time()
    return 8 <= current_time.hour <= 22