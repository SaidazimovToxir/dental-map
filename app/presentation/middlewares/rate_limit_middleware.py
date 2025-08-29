import time
from functools import wraps
from typing import Dict, Callable
from telebot import types
from app.infrastructure.cache.redis_client import redis_client
from app.core.utils.constants import TimeConstants
from app.core.utils.logger import get_logger

logger = get_logger(__name__)


class RateLimitMiddleware:
    def __init__(self):
        self.message_limits = {}  # In-memory fallback if Redis unavailable
        self.action_limits = {}

    def rate_limit_messages(self, max_messages: int = 20, window_seconds: int = 60):
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(self, message_or_call):
                try:
                    if isinstance(message_or_call, types.CallbackQuery):
                        user_id = message_or_call.from_user.id
                        chat_id = message_or_call.message.chat.id
                    else:
                        user_id = message_or_call.from_user.id
                        chat_id = message_or_call.chat.id

                    key = f"rate_limit_msg:{user_id}"
                    
                    if self._is_rate_limited(key, max_messages, window_seconds):
                        self._send_rate_limit_message(chat_id)
                        return

                    return func(self, message_or_call)

                except Exception as e:
                    logger.error(f"Rate limit middleware error: {e}")
                    return func(self, message_or_call)

            return wrapper
        return decorator

    def rate_limit_action(self, action_type: str, max_actions: int = 5, window_seconds: int = 3600):
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(self, message_or_call):
                try:
                    if isinstance(message_or_call, types.CallbackQuery):
                        user_id = message_or_call.from_user.id
                        chat_id = message_or_call.message.chat.id
                    else:
                        user_id = message_or_call.from_user.id
                        chat_id = message_or_call.chat.id

                    key = f"rate_limit_action:{action_type}:{user_id}"
                    
                    if self._is_rate_limited(key, max_actions, window_seconds):
                        self._send_action_limit_message(chat_id, action_type, window_seconds)
                        return

                    return func(self, message_or_call)

                except Exception as e:
                    logger.error(f"Action rate limit middleware error: {e}")
                    return func(self, message_or_call)

            return wrapper
        return decorator

    def rate_limit_registration(self, max_attempts: int = 3, window_seconds: int = 3600):
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(self, message_or_call):
                try:
                    if isinstance(message_or_call, types.CallbackQuery):
                        user_id = message_or_call.from_user.id
                        chat_id = message_or_call.message.chat.id
                    else:
                        user_id = message_or_call.from_user.id
                        chat_id = message_or_call.chat.id

                    key = f"rate_limit_reg:{user_id}"
                    
                    if self._is_rate_limited(key, max_attempts, window_seconds):
                        self._send_registration_limit_message(chat_id)
                        return

                    return func(self, message_or_call)

                except Exception as e:
                    logger.error(f"Registration rate limit middleware error: {e}")
                    return func(self, message_or_call)

            return wrapper
        return decorator

    def rate_limit_appointment_booking(self, max_bookings: int = 10, window_seconds: int = 86400):
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(self, message_or_call):
                try:
                    if isinstance(message_or_call, types.CallbackQuery):
                        user_id = message_or_call.from_user.id
                        chat_id = message_or_call.message.chat.id
                    else:
                        user_id = message_or_call.from_user.id
                        chat_id = message_or_call.chat.id

                    key = f"rate_limit_booking:{user_id}"
                    
                    if self._is_rate_limited(key, max_bookings, window_seconds):
                        self._send_booking_limit_message(chat_id)
                        return

                    return func(self, message_or_call)

                except Exception as e:
                    logger.error(f"Booking rate limit middleware error: {e}")
                    return func(self, message_or_call)

            return wrapper
        return decorator

    def _is_rate_limited(self, key: str, max_requests: int, window_seconds: int) -> bool:
        try:
            if redis_client.redis:
                current_requests = redis_client.get(key)
                if current_requests is None:
                    redis_client.setex(key, window_seconds, 1)
                    return False
                
                current_requests = int(current_requests)
                if current_requests >= max_requests:
                    return True
                
                redis_client.incr(key)
                return False
            else:
                # Fallback to in-memory
                return self._is_rate_limited_memory(key, max_requests, window_seconds)
                
        except Exception as e:
            logger.error(f"Rate limit check error: {e}")
            return False

    def _is_rate_limited_memory(self, key: str, max_requests: int, window_seconds: int) -> bool:
        current_time = time.time()
        
        if key not in self.message_limits:
            self.message_limits[key] = []
        
        # Clean old entries
        self.message_limits[key] = [
            timestamp for timestamp in self.message_limits[key]
            if current_time - timestamp < window_seconds
        ]
        
        if len(self.message_limits[key]) >= max_requests:
            return True
        
        self.message_limits[key].append(current_time)
        return False

    def _send_rate_limit_message(self, chat_id: int):
        message = (
            "Juda ko'p xabar yuboryapsiz. "
            "Iltimos, bir oz kuting va qayta urinib ko'ring."
        )
        try:
            # This would need to be implemented in the handler that uses this middleware
            pass
        except Exception as e:
            logger.error(f"Failed to send rate limit message: {e}")

    def _send_action_limit_message(self, chat_id: int, action_type: str, window_seconds: int):
        hours = window_seconds // 3600
        minutes = (window_seconds % 3600) // 60
        
        time_text = ""
        if hours > 0:
            time_text = f"{hours} soat"
        elif minutes > 0:
            time_text = f"{minutes} daqiqa"
        else:
            time_text = f"{window_seconds} soniya"
        
        message = f"Bu amalni juda ko'p marta bajardingiz. {time_text} kutib qayta urinib ko'ring."

    def _send_registration_limit_message(self, chat_id: int):
        message = (
            "Ro'yxatdan o'tishda juda ko'p urinish. "
            "1 soat kutib qayta urinib ko'ring yoki qo'llab-quvvatlash bilan bog'laning."
        )

    def _send_booking_limit_message(self, chat_id: int):
        message = (
            "Kuniga juda ko'p qabul bron qildingiz. "
            "Ertaga qayta urinib ko'ring yoki mavjud qabullaringizni tekshiring."
        )

    def get_user_rate_limit_status(self, user_id: int) -> Dict:
        try:
            status = {}
            
            # Check message rate limit
            msg_key = f"rate_limit_msg:{user_id}"
            if redis_client.redis:
                msg_count = redis_client.get(msg_key)
                msg_ttl = redis_client.ttl(msg_key)
                status['messages'] = {
                    'count': int(msg_count) if msg_count else 0,
                    'reset_in': msg_ttl if msg_ttl > 0 else 0
                }
            
            # Check booking rate limit
            booking_key = f"rate_limit_booking:{user_id}"
            if redis_client.redis:
                booking_count = redis_client.get(booking_key)
                booking_ttl = redis_client.ttl(booking_key)
                status['bookings'] = {
                    'count': int(booking_count) if booking_count else 0,
                    'reset_in': booking_ttl if booking_ttl > 0 else 0
                }
            
            return status
            
        except Exception as e:
            logger.error(f"Failed to get rate limit status: {e}")
            return {}

    def reset_user_rate_limits(self, user_id: int):
        try:
            if redis_client.redis:
                # Delete all rate limit keys for this user
                keys_pattern = f"rate_limit_*:{user_id}"
                keys = redis_client.keys(keys_pattern)
                if keys:
                    redis_client.delete(*keys)
            
            # Clear memory limits
            keys_to_remove = [key for key in self.message_limits.keys() if str(user_id) in key]
            for key in keys_to_remove:
                del self.message_limits[key]
                
            keys_to_remove = [key for key in self.action_limits.keys() if str(user_id) in key]
            for key in keys_to_remove:
                del self.action_limits[key]
                
        except Exception as e:
            logger.error(f"Failed to reset rate limits: {e}")


rate_limit_middleware = RateLimitMiddleware()