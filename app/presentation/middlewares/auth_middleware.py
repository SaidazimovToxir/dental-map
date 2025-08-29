from functools import wraps
from typing import Callable
from telebot import types
from app.config.database import get_db_session
from app.core.services import UserService, DentistService, AdminService
from app.core.utils.constants import Roles
from app.core.utils.logger import get_logger

logger = get_logger(__name__)


class AuthMiddleware:
    def __init__(self):
        self.blocked_users = set()

    def check_user_blocked(self, telegram_id: int) -> bool:
        return telegram_id in self.blocked_users

    def block_user(self, telegram_id: int):
        self.blocked_users.add(telegram_id)

    def unblock_user(self, telegram_id: int):
        self.blocked_users.discard(telegram_id)

    def require_user_registration(self, func: Callable) -> Callable:
        @wraps(func)
        def wrapper(self, message_or_call):
            try:
                if isinstance(message_or_call, types.CallbackQuery):
                    user_id = message_or_call.from_user.id
                    chat_id = message_or_call.message.chat.id
                else:
                    user_id = message_or_call.from_user.id
                    chat_id = message_or_call.chat.id

                if self.check_user_blocked(user_id):
                    self.send_message(
                        chat_id=chat_id,
                        text="🚫 Sizning hisobingiz bloklangan. Qo'llab-quvvatlash xizmati bilan bog'laning."
                    )
                    return

                with get_db_session() as db:
                    user_service = UserService(db)
                    user = user_service.get_by_telegram_id(user_id)
                    
                    if not user or not user.is_registration_complete:
                        self.send_message(
                            chat_id=chat_id,
                            text="📝 Avval ro'yxatdan o'tishingiz kerak. /start buyrug'ini bosing."
                        )
                        return

                return func(self, message_or_call)

            except Exception as e:
                logger.error(f"Auth middleware error: {e}")
                return

        return wrapper

    def require_dentist_registration(self, func: Callable) -> Callable:
        @wraps(func)
        def wrapper(self, message_or_call):
            try:
                if isinstance(message_or_call, types.CallbackQuery):
                    user_id = message_or_call.from_user.id
                    chat_id = message_or_call.message.chat.id
                else:
                    user_id = message_or_call.from_user.id
                    chat_id = message_or_call.chat.id

                with get_db_session() as db:
                    dentist_service = DentistService(db)
                    dentist = dentist_service.get_by_telegram_id(user_id)
                    
                    if not dentist:
                        self.send_message(
                            chat_id=chat_id,
                            text="🦷 Siz stomatolog sifatida ro'yxatdan o'tmagansiz."
                        )
                        return

                    if dentist.status.value != 'approved':
                        status_messages = {
                            'pending': '⏳ Arizangiz ko\'rib chiqilmoqda.',
                            'rejected': '❌ Arizangiz rad etilgan. Qayta ariza berishingiz mumkin.'
                        }
                        
                        self.send_message(
                            chat_id=chat_id,
                            text=status_messages.get(dentist.status.value, 'Noma\'lum holat')
                        )
                        return

                return func(self, message_or_call)

            except Exception as e:
                logger.error(f"Dentist auth middleware error: {e}")
                return

        return wrapper

    def require_admin_access(self, func: Callable) -> Callable:
        @wraps(func)
        def wrapper(self, message_or_call):
            try:
                if isinstance(message_or_call, types.CallbackQuery):
                    user_id = message_or_call.from_user.id
                    chat_id = message_or_call.message.chat.id
                else:
                    user_id = message_or_call.from_user.id
                    chat_id = message_or_call.chat.id

                with get_db_session() as db:
                    admin_service = AdminService(db)
                    admin = admin_service.get_by_telegram_id(user_id)
                    
                    if not admin or not admin.is_active:
                        self.send_message(
                            chat_id=chat_id,
                            text="🚫 Sizda admin huquqlari yo'q."
                        )
                        return

                return func(self, message_or_call)

            except Exception as e:
                logger.error(f"Admin auth middleware error: {e}")
                return

        return wrapper

    def require_super_admin_access(self, func: Callable) -> Callable:
        @wraps(func)
        def wrapper(self, message_or_call):
            try:
                if isinstance(message_or_call, types.CallbackQuery):
                    user_id = message_or_call.from_user.id
                    chat_id = message_or_call.message.chat.id
                else:
                    user_id = message_or_call.from_user.id
                    chat_id = message_or_call.chat.id

                with get_db_session() as db:
                    admin_service = AdminService(db)
                    admin = admin_service.get_by_telegram_id(user_id)
                    
                    if not admin or admin.role != Roles.SUPER_ADMIN or not admin.is_active:
                        self.send_message(
                            chat_id=chat_id,
                            text="🚫 Sizda super admin huquqlari yo'q."
                        )
                        return

                return func(self, message_or_call)

            except Exception as e:
                logger.error(f"Super admin auth middleware error: {e}")
                return

        return wrapper

    def check_subscription_active(self, func: Callable) -> Callable:
        @wraps(func)
        def wrapper(self, message_or_call):
            try:
                if isinstance(message_or_call, types.CallbackQuery):
                    user_id = message_or_call.from_user.id
                    chat_id = message_or_call.message.chat.id
                else:
                    user_id = message_or_call.from_user.id
                    chat_id = message_or_call.chat.id

                with get_db_session() as db:
                    dentist_service = DentistService(db)
                    dentist = dentist_service.get_by_telegram_id(user_id)
                    
                    if not dentist:
                        return func(self, message_or_call)

                    if not dentist.is_premium or not dentist.subscription_active:
                        self.send_message(
                            chat_id=chat_id,
                            text="💰 Ushbu xizmat uchun obuna kerak. To'lovni amalga oshiring.",
                            reply_markup=self._get_subscription_keyboard()
                        )
                        return

                return func(self, message_or_call)

            except Exception as e:
                logger.error(f"Subscription check middleware error: {e}")
                return

        return wrapper

    def _get_subscription_keyboard(self):
        keyboard = types.InlineKeyboardMarkup()
        pay_btn = types.InlineKeyboardButton("💳 To'lov qilish", callback_data="make_payment")
        info_btn = types.InlineKeyboardButton("ℹ️ Ma'lumot", callback_data="subscription_info")
        keyboard.add(pay_btn, info_btn)
        return keyboard


auth_middleware = AuthMiddleware()