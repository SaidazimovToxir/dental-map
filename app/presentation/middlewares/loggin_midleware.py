import time
import json
from functools import wraps
from typing import Callable, Any
from telebot import types
from app.core.utils.logger import get_logger
from app.config.database import get_db_session
from app.core.services import UserService

logger = get_logger(__name__)


class LoggingMiddleware:
    def __init__(self):
        self.sensitive_data = ['password', 'token', 'secret', 'key', 'phone']

    def log_message(self, func: Callable) -> Callable:
        @wraps(func)
        def wrapper(self, message: types.Message):
            start_time = time.time()
            
            try:
                user_info = self._extract_user_info(message.from_user)
                message_info = self._extract_message_info(message)
                
                logger.info(
                    f"Message received - User: {user_info['id']} (@{user_info['username']}) "
                    f"Chat: {message.chat.id} Type: {message.content_type}"
                )
                
                logger.debug(f"Message details: {message_info}")
                
                result = func(self, message)
                
                execution_time = time.time() - start_time
                logger.info(
                    f"Message processed - Handler: {func.__name__} "
                    f"Time: {execution_time:.3f}s Status: Success"
                )
                
                return result
                
            except Exception as e:
                execution_time = time.time() - start_time
                logger.error(
                    f"Message processing failed - Handler: {func.__name__} "
                    f"Time: {execution_time:.3f}s Error: {str(e)}"
                )
                raise
                
        return wrapper

    def log_callback(self, func: Callable) -> Callable:
        @wraps(func)
        def wrapper(self, call: types.CallbackQuery):
            start_time = time.time()
            
            try:
                user_info = self._extract_user_info(call.from_user)
                
                logger.info(
                    f"Callback received - User: {user_info['id']} (@{user_info['username']}) "
                    f"Data: {call.data}"
                )
                
                result = func(self, call)
                
                execution_time = time.time() - start_time
                logger.info(
                    f"Callback processed - Handler: {func.__name__} "
                    f"Time: {execution_time:.3f}s Status: Success"
                )
                
                return result
                
            except Exception as e:
                execution_time = time.time() - start_time
                logger.error(
                    f"Callback processing failed - Handler: {func.__name__} "
                    f"Time: {execution_time:.3f}s Error: {str(e)}"
                )
                raise
                
        return wrapper

    def log_user_action(self, action_type: str):
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(self, message_or_call):
                try:
                    if isinstance(message_or_call, types.CallbackQuery):
                        user_id = message_or_call.from_user.id
                        username = message_or_call.from_user.username
                    else:
                        user_id = message_or_call.from_user.id
                        username = message_or_call.from_user.username
                    
                    logger.info(
                        f"User action - Action: {action_type} User: {user_id} (@{username})"
                    )
                    
                    result = func(self, message_or_call)
                    
                    # Log to database if needed
                    self._save_user_activity(user_id, action_type)
                    
                    return result
                    
                except Exception as e:
                    logger.error(f"User action logging failed: {e}")
                    raise
                    
            return wrapper
        return decorator

    def log_admin_action(self, func: Callable) -> Callable:
        @wraps(func)
        def wrapper(self, message_or_call):
            try:
                if isinstance(message_or_call, types.CallbackQuery):
                    user_id = message_or_call.from_user.id
                    username = message_or_call.from_user.username
                else:
                    user_id = message_or_call.from_user.id
                    username = message_or_call.from_user.username
                
                logger.warning(
                    f"Admin action - Handler: {func.__name__} Admin: {user_id} (@{username})"
                )
                
                result = func(self, message_or_call)
                
                return result
                
            except Exception as e:
                logger.error(f"Admin action logging failed: {e}")
                raise
                
        return wrapper

    def log_sensitive_action(self, action_description: str):
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(self, message_or_call, *args, **kwargs):
                try:
                    if isinstance(message_or_call, types.CallbackQuery):
                        user_id = message_or_call.from_user.id
                    else:
                        user_id = message_or_call.from_user.id
                    
                    # Sanitize sensitive data from args/kwargs
                    safe_args = self._sanitize_data(args)
                    safe_kwargs = self._sanitize_data(kwargs)
                    
                    logger.warning(
                        f"Sensitive action - Action: {action_description} "
                        f"User: {user_id} Args: {safe_args} Kwargs: {safe_kwargs}"
                    )
                    
                    result = func(self, message_or_call, *args, **kwargs)
                    
                    return result
                    
                except Exception as e:
                    logger.error(f"Sensitive action logging failed: {e}")
                    raise
                    
            return wrapper
        return decorator

    def _extract_user_info(self, user: types.User) -> dict:
        return {
            'id': user.id,
            'username': user.username or 'None',
            'first_name': user.first_name or '',
            'last_name': user.last_name or '',
            'language_code': user.language_code or 'unknown'
        }

    def _extract_message_info(self, message: types.Message) -> dict:
        info = {
            'message_id': message.message_id,
            'date': message.date,
            'content_type': message.content_type,
            'chat_type': message.chat.type,
            'text': message.text[:100] if message.text else None  # Truncate long texts
        }
        
        if message.reply_to_message:
            info['reply_to'] = message.reply_to_message.message_id
            
        return self._sanitize_data(info)

    def _sanitize_data(self, data: Any) -> Any:
        if isinstance(data, dict):
            return {
                key: self._sanitize_data(value) if not any(sensitive in key.lower() 
                     for sensitive in self.sensitive_data) else '[REDACTED]'
                for key, value in data.items()
            }
        elif isinstance(data, (list, tuple)):
            return [self._sanitize_data(item) for item in data]
        elif isinstance(data, str):
            if len(data) > 20 and any(sensitive in data.lower() 
                                    for sensitive in self.sensitive_data):
                return '[REDACTED]'
        
        return data

    def _save_user_activity(self, user_id: int, action_type: str):
        try:
            with get_db_session() as db:
                user_service = UserService(db)
                user_service.update_last_activity(user_id, action_type)
        except Exception as e:
            logger.error(f"Failed to save user activity: {e}")


logging_middleware = LoggingMiddleware()