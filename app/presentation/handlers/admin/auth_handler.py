from telebot import types
from app.config.database import get_db_session
from app.presentation.handlers.base_handler import BaseHandler
from app.presentation.keyboards.admin.main_keyboard import AdminMainKeyboard
from app.presentation.texts.uzbek.admin_texts import AdminTextsUz
from app.presentation.texts.russian.admin_texts import AdminTextsRu
from app.core.services import AdminService
from app.core.utils.enums import AdminStateEnum
from app.core.utils.constants import Emojis
from app.config.bot_config import bot

class AdminAuthHandler(BaseHandler):
    def __init__(self):
        super().__init__()
        self.admin_keyboard = AdminMainKeyboard()
        self.texts_uz = AdminTextsUz()
        self.texts_ru = AdminTextsRu()

    def handle_admin_start(self, message: types.Message):
        """Handle admin start command"""
        try:
            with get_db_session() as db:
                admin_service = AdminService(db)
                
                # Check if user is admin
                admin = admin_service.get_by_telegram_id(message.from_user.id)
                
                if not admin:
                    self.send_message(
                        chat_id=message.chat.id,
                        text=f"{Emojis.ACCESS_DENIED} Sizda admin huquqlari yo'q."
                    )
                    return
                
                if not admin.is_active:
                    self.send_message(
                        chat_id=message.chat.id,
                        text=f"{Emojis.WARNING} Sizning admin profilingiz faol emas."
                    )
                    return
                
                # Login admin
                admin_service.login_admin(admin.telegram_id)
                
                # Save admin session
                self._save_admin_session(admin)
                
                texts = self.texts_uz if admin.language == 'uz' else self.texts_ru
                
                # Send welcome message
                welcome_text = texts.get_admin_welcome_message(admin.full_name, admin.role.value)
                
                self.send_message(
                    chat_id=message.chat.id,
                    text=welcome_text,
                    reply_markup=self.admin_keyboard.get_main_keyboard(admin.role, admin.language)
                )
                
                self.log_user_action(admin.telegram_id, "ADMIN_LOGIN", f"role={admin.role.value}")

        except Exception as e:
            self.handle_error(e, message.from_user.id, "admin_start")

    def check_admin_permissions(self, telegram_id: int, required_permission: str) -> bool:
        """Check if admin has required permission"""
        try:
            with get_db_session() as db:
                admin_service = AdminService(db)
                return admin_service.has_permission(telegram_id, required_permission)
        except:
            return False

    def get_admin_info(self, telegram_id: int):
        """Get admin information"""
        try:
            with get_db_session() as db:
                admin_service = AdminService(db)
                return admin_service.get_by_telegram_id(telegram_id)
        except:
            return None

    def require_admin_permission(self, permission: str):
        """Decorator to require admin permission"""
        def decorator(func):
            def wrapper(self, message_or_call):
                telegram_id = None
                if isinstance(message_or_call, types.Message):
                    telegram_id = message_or_call.from_user.id
                elif isinstance(message_or_call, types.CallbackQuery):
                    telegram_id = message_or_call.from_user.id
                
                if not telegram_id:
                    return
                
                if not self.check_admin_permissions(telegram_id, permission):
                    self.send_message(
                        chat_id=telegram_id,
                        text=f"{Emojis.ACCESS_DENIED} Sizda bu amal uchun ruxsat yo'q."
                    )
                    return
                
                return func(self, message_or_call)
            return wrapper
        return decorator

    def require_super_admin(self):
        """Decorator to require super admin role"""
        def decorator(func):
            def wrapper(self, message_or_call):
                telegram_id = None
                if isinstance(message_or_call, types.Message):
                    telegram_id = message_or_call.from_user.id
                elif isinstance(message_or_call, types.CallbackQuery):
                    telegram_id = message_or_call.from_user.id
                
                if not telegram_id:
                    return
                
                with get_db_session() as db:
                    admin_service = AdminService(db)
                    if not admin_service.is_super_admin(telegram_id):
                        self.send_message(
                            chat_id=telegram_id,
                            text=f"{Emojis.ACCESS_DENIED} Faqat Super Admin ruxsati bilan."
                        )
                        return
                
                return func(self, message_or_call)
            return wrapper
        return decorator

    def handle_admin_help(self, message: types.Message):
        """Handle admin help command"""
        try:
            admin = self.get_admin_info(message.from_user.id)
            if not admin:
                return
            
            texts = self.texts_uz if admin.language == 'uz' else self.texts_ru
            help_text = texts.get_help_message(admin.role.value)
            
            self.send_message(
                chat_id=message.chat.id,
                text=help_text,
                reply_markup=self.admin_keyboard.get_help_keyboard(admin.language)
            )

        except Exception as e:
            self.handle_error(e, message.from_user.id, "admin_help")

    def _save_admin_session(self, admin):
        """Save admin session data"""
        try:
            session_data = {
                'admin_id': admin.id,
                'telegram_id': admin.telegram_id,
                'role': admin.role.value,
                'permissions': self._get_admin_permissions_dict(admin),
                'login_time': admin.last_login.isoformat() if admin.last_login else None,
                'language': admin.language
            }
            
            # Save session for 24 hours
            from app.infrastructure.cache.cache_service import cache_service
            cache_service.set_admin_session(admin.telegram_id, session_data, expire=86400)
            
        except Exception as e:
            # Log error but don't fail auth
            pass

    def _get_admin_permissions_dict(self, admin) -> dict:
        """Get admin permissions as dictionary"""
        return {
            'manage_users': admin.can_manage_users,
            'manage_dentists': admin.can_manage_dentists,
            'manage_appointments': admin.can_manage_appointments,
            'manage_payments': admin.can_manage_payments,
            'view_statistics': admin.can_view_statistics,
            'export_data': admin.can_export_data,
            'send_broadcasts': admin.can_send_broadcasts,
            'moderate_reviews': admin.can_moderate_reviews
        }

# Admin command
@bot.message_handler(commands=['admin'])
def handle_admin_command(message):
    handler = AdminAuthHandler()
    handler.handle_admin_start(message)

# Admin help command
@bot.message_handler(commands=['admin_help'])
def handle_admin_help_command(message):
    handler = AdminAuthHandler()
    handler.handle_admin_help(message)