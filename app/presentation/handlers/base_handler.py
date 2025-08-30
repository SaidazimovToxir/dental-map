from typing import Optional, Dict, Any
import telebot
from telebot import types
from app.config.bot_config import bot
from app.config.database import get_db_session
from app.core.services import UserService, DentistService, AdminService
from app.infrastructure.cache.cache_service import cache_service
from app.core.utils import get_logger, bot_logger
from app.core.utils.exceptions import *

logger = get_logger(__name__)

class BaseHandler:
    def __init__(self):
        self.bot = bot

    def get_user_service(self, db_session):
        return UserService(db_session)

    def get_dentist_service(self, db_session):
        return DentistService(db_session)

    def get_admin_service(self, db_session):
        return AdminService(db_session)

    def get_user_from_message(self, message: types.Message, db_session):
        user_service = self.get_user_service(db_session)
        return user_service.get_or_create_user(
            telegram_id=message.from_user.id,
            first_name=message.from_user.first_name or "Unknown",
            username=message.from_user.username,
            phone_number=None  # User keyin telefon raqamini kiritadi
        )

    def get_user_from_callback(self, call: types.CallbackQuery, db_session):
        user_service = self.get_user_service(db_session)
        return user_service.get_or_create_user(
            telegram_id=call.from_user.id,
            first_name=call.from_user.first_name or "Unknown",
            username=call.from_user.username,
            phone_number=None  # User keyin telefon raqamini kiritadi
        )

    def get_user_state(self, user_id: int) -> Optional[str]:
        return cache_service.get_user_state(user_id)

    def set_user_state(self, user_id: int, state: str):
        cache_service.set_user_state(user_id, state)

    def clear_user_state(self, user_id: int):
        cache_service.clear_user_state(user_id)

    def check_user_state(self, user_id: int, expected_state: str) -> bool:
        """Check if user is in expected state"""
        current_state = self.get_user_state(user_id)
        return current_state == expected_state

    def is_user_in_state(self, user_id: int, expected_state: str) -> bool:
        """Check if user is in expected state (alias for check_user_state)"""
        return self.check_user_state(user_id, expected_state)

    def get_user_data(self, user_id: int) -> Dict[str, Any]:
        return cache_service.get_user_data(user_id)

    def set_user_data(self, user_id: int, data: Dict[str, Any]):
        cache_service.set_user_data(user_id, data)

    def update_user_data(self, user_id: int, field: str, value: Any):
        cache_service.update_user_data(user_id, field, value)

    def clear_user_data(self, user_id: int):
        cache_service.clear_user_data(user_id)

    def send_message(self, chat_id: int, text: str, reply_markup=None, parse_mode='HTML'):
        try:
            return self.bot.send_message(
                chat_id=chat_id,
                text=text,
                reply_markup=reply_markup,
                parse_mode=parse_mode,
                disable_web_page_preview=True
            )
        except Exception as e:
            logger.error(f"Error sending message to {chat_id}: {e}")
            return None

    def edit_message(self, chat_id: int, message_id: int, text: str, reply_markup=None):
        try:
            return self.bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text=text,
                reply_markup=reply_markup,
                parse_mode='HTML',
                disable_web_page_preview=True
            )
        except Exception as e:
            logger.error(f"Error editing message {message_id}: {e}")
            return None

    def delete_message(self, chat_id: int, message_id: int):
        try:
            return self.bot.delete_message(chat_id=chat_id, message_id=message_id)
        except Exception as e:
            logger.error(f"Error deleting message {message_id}: {e}")
            return None

    def answer_callback_query(self, callback_query_id: str, text: str = None, show_alert: bool = False):
        try:
            return self.bot.answer_callback_query(
                callback_query_id=callback_query_id,
                text=text,
                show_alert=show_alert
            )
        except Exception as e:
            logger.error(f"Error answering callback query: {e}")
            return None

    def handle_error(self, e: Exception, user_id: int = None, context: str = None):
        bot_logger.log_error(e, context, user_id)
        
        error_message = "❌ Xatolik yuz berdi. Iltimos, qayta urinib ko'ring."
        
        if isinstance(e, UserNotFoundException):
            error_message = "❌ Foydalanuvchi topilmadi."
        elif isinstance(e, ValidationException):
            error_message = f"❌ Noto'g'ri ma'lumot: {str(e)}"
        elif isinstance(e, AccessDeniedException):
            error_message = "🚫 Ruxsat berilmagan."
        
        if user_id:
            self.send_message(user_id, error_message)
        
        return error_message

    def log_user_action(self, user_id: int, action: str, details: str = None):
        bot_logger.log_user_action(user_id, action, details)