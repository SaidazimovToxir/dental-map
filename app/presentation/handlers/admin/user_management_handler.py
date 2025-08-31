from telebot import types
from datetime import datetime, timedelta
from app.config.database import get_db_session
from app.core.utils.decorators import require_admin_permission
from app.presentation.handlers.admin.auth_handler import AdminAuthHandler
from app.presentation.keyboards.admin.main_keyboard import AdminMainKeyboard
from app.presentation.texts.uzbek.admin_texts import AdminTextsUz
from app.core.services import UserService, AppointmentService
from app.core.utils.constants import Emojis
from app.core.utils.helpers import format_datetime, paginate_list
from app.config.bot_config import bot


class UserManagementHandler(AdminAuthHandler):
    def __init__(self):
        super().__init__()
        self.admin_keyboard = AdminMainKeyboard()
        self.texts = AdminTextsUz()

    @require_admin_permission('manage_users')
    def handle_user_management(self, message: types.Message):
        try:
            admin = self.get_admin_info(message.from_user.id)
            if not admin:
                return
            
            self.send_message(
                chat_id=message.chat.id,
                text=self.texts.get_user_management_message(),
                reply_markup=self.admin_keyboard.get_user_management_keyboard(admin.language)
            )

        except Exception as e:
            self.handle_error(e, message.from_user.id, "user_management")

    @require_admin_permission('manage_users')
    def handle_active_users(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            with get_db_session() as db:
                user_service = UserService(db)
                
                # Get active users (last 30 days)
                thirty_days_ago = datetime.now() - timedelta(days=30)
                active_users = user_service.get_active_users(since=thirty_days_ago)
                
                if not active_users:
                    self.edit_message(
                        chat_id=call.message.chat.id,
                        message_id=call.message.message_id,
                        text=self.texts.get_no_active_users_message(),
                        reply_markup=self._get_back_to_management_keyboard(admin.language)
                    )
                    return
                
                # Paginate users
                page = 0
                paginated = paginate_list(active_users, page, per_page=10)
                
                self._show_users_list(
                    call.message.chat.id, 
                    call.message.message_id,
                    paginated['items'], 
                    page, 
                    paginated['total_pages'],
                    "active",
                    admin.language
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "active_users")

    @require_admin_permission('manage_users')
    def handle_user_search(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            self.set_user_state(call.from_user.id, "AWAITING_USER_SEARCH")
            
            self.edit_message(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=self.texts.get_user_search_message(),
                reply_markup=self._get_cancel_search_keyboard(admin.language)
            )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "user_search")

    def handle_user_search_input(self, message: types.Message):
        try:
            if not self.check_user_state(message.from_user.id, "AWAITING_USER_SEARCH"):
                return
            
            admin = self.get_admin_info(message.from_user.id)
            if not admin:
                return
            
            search_query = message.text.strip()
            
            with get_db_session() as db:
                user_service = UserService(db)
                found_users = user_service.search_users(search_query)
                
                if not found_users:
                    self.send_message(
                        chat_id=message.chat.id,
                        text=self.texts.get_user_not_found_message(search_query),
                        reply_markup=self._get_back_to_management_keyboard(admin.language)
                    )
                else:
                    self._show_users_list(
                        message.chat.id, 
                        None,
                        found_users[:10], 
                        0, 
                        1,
                        "search",
                        admin.language
                    )
                
                self.clear_user_state(message.from_user.id)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "user_search_input")

    @require_admin_permission('manage_users')
    def handle_view_user(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            user_id = int(call.data.split('_')[2])  # view_user_123
            
            with get_db_session() as db:
                user_service = UserService(db)
                appointment_service = AppointmentService(db)
                
                user = user_service.get_by_id(user_id)
                if not user:
                    self.answer_callback_query(call.id, "Foydalanuvchi topilmadi", show_alert=True)
                    return
                
                # Get user statistics
                appointments_count = appointment_service.get_user_appointments_count(user.id)
                
                user_info = self._build_user_info(user, appointments_count)
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=self.texts.get_user_detail_message(user_info),
                    reply_markup=self._get_user_actions_keyboard(user.id, admin.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "view_user")

    @require_admin_permission('manage_users')
    def handle_user_appointments(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            user_id = int(call.data.split('_')[2])  # user_appointments_123
            
            with get_db_session() as db:
                appointment_service = AppointmentService(db)
                user_service = UserService(db)
                
                user = user_service.get_by_id(user_id)
                appointments = appointment_service.get_user_appointments(user_id)
                
                if not appointments:
                    self.edit_message(
                        call.message.chat.id,
                        call.message.message_id,
                        f"📅 {user.full_name} qabullar tarixi\n\n❌ Qabullar yo'q",
                        reply_markup=self._get_back_to_user_keyboard(user_id, admin.language)
                    )
                    return
                
                appointments_text = f"📅 <b>{user.full_name} qabullar</b>\n\n"
                
                for apt in appointments[:10]:
                    appointments_text += f"🕐 {format_datetime(apt.appointment_date)}\n"
                    appointments_text += f"🦷 Dr. {apt.dentist.full_name}\n"
                    appointments_text += f"📍 {apt.status.value}\n\n"
                
                self.edit_message(
                    call.message.chat.id,
                    call.message.message_id,
                    appointments_text,
                    reply_markup=self._get_back_to_user_keyboard(user_id, admin.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "user_appointments")

    @require_admin_permission('manage_users')
    def handle_block_user(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            user_id = int(call.data.split('_')[2])  # block_user_123
            
            self.edit_message(
                call.message.chat.id,
                call.message.message_id,
                self.texts.get_block_user_confirm_message(),
                reply_markup=self._get_block_confirm_keyboard(user_id, admin.language)
            )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "block_user")

    @require_admin_permission('manage_users')
    def handle_confirm_block_user(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            user_id = int(call.data.split('_')[3])  # confirm_block_user_123
            
            with get_db_session() as db:
                user_service = UserService(db)
                user = user_service.block_user(user_id)
                
                if user:
                    self.edit_message(
                        call.message.chat.id,
                        call.message.message_id,
                        self.texts.get_user_blocked_message(user.full_name or "Noma'lum"),
                        reply_markup=self._get_back_to_management_keyboard(admin.language)
                    )
                else:
                    self.answer_callback_query(call.id, "Xatolik yuz berdi", show_alert=True)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "confirm_block_user")

    @require_admin_permission('manage_users')
    def handle_user_statistics(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            with get_db_session() as db:
                user_service = UserService(db)
                
                # Get statistics
                stats = user_service.get_user_statistics()
                
                self.edit_message(
                    call.message.chat.id,
                    call.message.message_id,
                    self.texts.get_user_stats_message(stats),
                    reply_markup=self._get_back_to_management_keyboard(admin.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "user_statistics")

    def _show_users_list(self, chat_id: int, message_id: int, users: list, 
                        page: int, total_pages: int, list_type: str, language: str):
        try:
            list_text = f"👥 <b>Foydalanuvchilar</b>\n\n"
            
            for user in users:
                list_text += (
                    f"👤 <b>{user.full_name or 'Noma\'lum'}</b>\n"
                    f"   📞 {user.phone_number or 'Yo\'q'}\n"
                    f"   📍 {user.region or 'Noma\'lum'}, {user.district or ''}\n"
                    f"   📅 {format_datetime(user.created_at, 'short')}\n\n"
                )
            
            list_text += f"📄 Sahifa {page + 1}/{total_pages}"
            
            keyboard = self._get_users_list_keyboard(users, page, total_pages, list_type, language)
            
            if message_id:
                self.edit_message(chat_id, message_id, list_text, keyboard)
            else:
                self.send_message(chat_id, list_text, keyboard)

        except Exception as e:
            self.handle_error(e, None, "_show_users_list")

    def _build_user_info(self, user, appointments_count: int) -> dict:
        return {
            'name': user.full_name or 'Noma\'lum',
            'phone': user.phone_number or 'Kiritilmagan',
            'username': user.telegram_username or 'Yo\'q',
            'location': f"{user.region or 'Noma\'lum'}, {user.district or ''}",
            'created_at': format_datetime(user.created_at),
            'last_activity': format_datetime(user.updated_at) if user.updated_at else 'Ma\'lum emas',
            'appointments_count': appointments_count,
            'reviews_count': 0,  # Will be implemented when review service is ready
            'message_count': 0,  # Will be implemented with analytics
            'is_blocked': getattr(user, 'is_blocked', False)
        }

    def _get_users_list_keyboard(self, users: list, page: int, total_pages: int,
                                list_type: str, language: str):
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        
        # Add user buttons
        for user in users:
            btn_text = f"👤 {user.full_name or 'Noma\'lum'}"
            if getattr(user, 'is_blocked', False):
                btn_text = f"🚫 {btn_text}"
            
            btn = types.InlineKeyboardButton(
                btn_text,
                callback_data=f"view_user_{user.id}"
            )
            keyboard.add(btn)
        
        # Pagination
        if total_pages > 1:
            pagination_row = []
            if page > 0:
                pagination_row.append(types.InlineKeyboardButton("◀️", callback_data=f"users_page_prev_{list_type}"))
            pagination_row.append(types.InlineKeyboardButton(f"📄 {page+1}/{total_pages}", callback_data="noop"))
            if page < total_pages - 1:
                pagination_row.append(types.InlineKeyboardButton("▶️", callback_data=f"users_page_next_{list_type}"))
            keyboard.row(*pagination_row)
        
        # Back button
        back_btn = types.InlineKeyboardButton(
            "🔙 Boshqaruvga",
            callback_data="admin_user_management"
        )
        keyboard.add(back_btn)
        
        return keyboard

    def _get_user_actions_keyboard(self, user_id: int, language: str):
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        appointments_btn = types.InlineKeyboardButton(
            "📅 Qabullar", 
            callback_data=f"user_appointments_{user_id}"
        )
        block_btn = types.InlineKeyboardButton(
            "🚫 Bloklash", 
            callback_data=f"block_user_{user_id}"
        )
        back_btn = types.InlineKeyboardButton(
            "🔙 Orqaga", 
            callback_data="admin_active_users"
        )
        
        keyboard.add(appointments_btn, block_btn)
        keyboard.add(back_btn)
        
        return keyboard

    def _get_back_to_user_keyboard(self, user_id: int, language: str):
        keyboard = types.InlineKeyboardMarkup()
        back_btn = types.InlineKeyboardButton(
            "🔙 Foydalanuvchiga",
            callback_data=f"view_user_{user_id}"
        )
        keyboard.add(back_btn)
        return keyboard

    def _get_back_to_management_keyboard(self, language: str):
        keyboard = types.InlineKeyboardMarkup()
        back_btn = types.InlineKeyboardButton(
            "🔙 Boshqaruvga",
            callback_data="admin_user_management"
        )
        keyboard.add(back_btn)
        return keyboard

    def _get_cancel_search_keyboard(self, language: str):
        keyboard = types.InlineKeyboardMarkup()
        cancel_btn = types.InlineKeyboardButton(
            "❌ Bekor qilish",
            callback_data="admin_user_management"
        )
        keyboard.add(cancel_btn)
        return keyboard

    def _get_block_confirm_keyboard(self, user_id: int, language: str):
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        confirm_btn = types.InlineKeyboardButton(
            "✅ Ha, bloklash",
            callback_data=f"confirm_block_user_{user_id}"
        )
        cancel_btn = types.InlineKeyboardButton(
            "❌ Bekor qilish",
            callback_data=f"view_user_{user_id}"
        )
        
        keyboard.add(confirm_btn, cancel_btn)
        return keyboard

# User management callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('admin_users_'))
def handle_user_management_wrapper(call):
    handler = UserManagementHandler()
    handler.handle_user_management(call)

# View user callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('view_user_'))
def handle_view_user_wrapper(call):
    handler = UserManagementHandler()
    handler.handle_view_user(call)

# Block/unblock user callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('block_user_'))
def handle_block_user_wrapper(call):
    handler = UserManagementHandler()
    handler.handle_block_user(call)

@bot.callback_query_handler(func=lambda call: call.data.startswith('unblock_user_'))
def handle_unblock_user_wrapper(call):
    handler = UserManagementHandler()
    handler.handle_unblock_user(call)