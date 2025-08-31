from telebot import types
from datetime import datetime, timedelta
from app.config.database import get_db_session
from app.core.utils.decorators import require_admin_permission
from app.presentation.handlers.admin.auth_handler import AdminAuthHandler
from app.presentation.keyboards.admin.main_keyboard import AdminMainKeyboard
from app.presentation.texts.uzbek.admin_texts import AdminTextsUz
from app.core.services import UserService, DentistService, AppointmentService, PaymentService
from app.core.utils.constants import Emojis
from app.core.utils.helpers import format_datetime
from app.config.bot_config import bot


class AdminStatisticsHandler(AdminAuthHandler):
    def __init__(self):
        super().__init__()
        self.admin_keyboard = AdminMainKeyboard()
        self.texts = AdminTextsUz()

    @require_admin_permission('view_statistics')
    def handle_statistics_menu(self, message: types.Message):
        try:
            admin = self.get_admin_info(message.from_user.id)
            if not admin:
                return
            
            self.send_message(
                chat_id=message.chat.id,
                text=self.texts.get_statistics_menu_message(),
                reply_markup=self._get_statistics_keyboard(admin.language)
            )

        except Exception as e:
            self.handle_error(e, message.from_user.id, "statistics_menu")

    @require_admin_permission('view_statistics')
    def handle_general_stats(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            with get_db_session() as db:
                stats = self._get_general_statistics(db)
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=self.texts.get_general_stats_message(stats),
                    reply_markup=self._get_back_to_stats_keyboard(admin.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "general_stats")

    @require_admin_permission('view_statistics')
    def handle_user_stats(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            with get_db_session() as db:
                user_service = UserService(db)
                stats = user_service.get_user_statistics()
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=self.texts.get_user_stats_message(stats),
                    reply_markup=self._get_back_to_stats_keyboard(admin.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "user_stats")

    @require_admin_permission('view_statistics')
    def handle_dentist_stats(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            with get_db_session() as db:
                dentist_service = DentistService(db)
                stats = dentist_service.get_dentist_statistics()
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=self.texts.get_dentist_stats_message(stats),
                    reply_markup=self._get_back_to_stats_keyboard(admin.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "dentist_stats")

    @require_admin_permission('view_statistics')
    def handle_appointment_stats(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            with get_db_session() as db:
                appointment_service = AppointmentService(db)
                stats = appointment_service.get_appointment_statistics()
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=self.texts.get_appointment_stats_message(stats),
                    reply_markup=self._get_back_to_stats_keyboard(admin.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "appointment_stats")

    @require_admin_permission('view_statistics')
    def handle_payment_stats(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            with get_db_session() as db:
                payment_service = PaymentService(db)
                stats = payment_service.get_payment_statistics()
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=self.texts.get_payment_stats_message(stats),
                    reply_markup=self._get_back_to_stats_keyboard(admin.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "payment_stats")

    @require_admin_permission('view_statistics')
    def handle_daily_report(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            with get_db_session() as db:
                today = datetime.now().date()
                report = self._generate_daily_report(db, today)
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=report,
                    reply_markup=self._get_back_to_stats_keyboard(admin.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "daily_report")

    @require_admin_permission('view_statistics')
    def handle_weekly_report(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            with get_db_session() as db:
                end_date = datetime.now().date()
                start_date = end_date - timedelta(days=7)
                report = self._generate_weekly_report(db, start_date, end_date)
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=report,
                    reply_markup=self._get_back_to_stats_keyboard(admin.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "weekly_report")

    @require_admin_permission('view_statistics')
    def handle_monthly_report(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            with get_db_session() as db:
                today = datetime.now().date()
                start_date = today.replace(day=1)
                report = self._generate_monthly_report(db, start_date, today)
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=report,
                    reply_markup=self._get_back_to_stats_keyboard(admin.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "monthly_report")

    def _get_general_statistics(self, db) -> dict:
        user_service = UserService(db)
        dentist_service = DentistService(db)
        appointment_service = AppointmentService(db)
        
        return {
            'total_users': user_service.get_total_count(),
            'active_users': user_service.get_active_count(),
            'total_dentists': dentist_service.get_total_count(),
            'approved_dentists': dentist_service.get_approved_count(),
            'pending_dentists': dentist_service.get_pending_count(),
            'total_appointments': appointment_service.get_total_count(),
            'completed_appointments': appointment_service.get_completed_count(),
            'today_appointments': appointment_service.get_today_count()
        }

    def _generate_daily_report(self, db, date) -> str:
        user_service = UserService(db)
        dentist_service = DentistService(db)
        appointment_service = AppointmentService(db)
        
        new_users = user_service.get_daily_registrations(date)
        new_dentists = dentist_service.get_daily_registrations(date)
        appointments = appointment_service.get_daily_appointments(date)
        
        return f"""📊 <b>Kunlik hisobot - {date.strftime('%d.%m.%Y')}</b>

👥 <b>Foydalanuvchilar:</b>
• Yangi ro'yxatdan o'tgan: {len(new_users)}
• Faol foydalanuvchilar: {user_service.get_daily_active_count(date)}

🦷 <b>Stomatologlar:</b>
• Yangi arizalar: {len(new_dentists)}
• Tasdiqlangan: {dentist_service.get_daily_approved_count(date)}

📅 <b>Qabullar:</b>
• Jami qabullar: {len(appointments)}
• Yakunlangan: {appointment_service.get_daily_completed_count(date)}
• Bekor qilingan: {appointment_service.get_daily_cancelled_count(date)}

💰 <b>To'lovlar:</b>
• Muvaffaqiyatli: {0}
• Jami summa: 0 so'm"""

    def _generate_weekly_report(self, db, start_date, end_date) -> str:
        return f"""📊 <b>Haftalik hisobot</b>
<b>Davr:</b> {start_date.strftime('%d.%m')} - {end_date.strftime('%d.%m.%Y')}

👥 <b>Foydalanuvchilar:</b>
• Yangi: {0}
• O'sish: +{0}%

🦷 <b>Stomatologlar:</b>
• Yangi: {0}
• Tasdiqlangan: {0}

📅 <b>Qabullar:</b>
• Jami: {0}
• Yakunlangan: {0}
• Muvaffaqiyat darajasi: {0}%

💰 <b>Daromad:</b>
• Haftalik: {0} so'm
• O'sish: +{0}%"""

    def _generate_monthly_report(self, db, start_date, end_date) -> str:
        return f"""📊 <b>Oylik hisobot</b>
<b>Davr:</b> {start_date.strftime('%d.%m')} - {end_date.strftime('%d.%m.%Y')}

👥 <b>Foydalanuvchilar:</b>
• Yangi ro'yxatdan o'tgan: {0}
• Faol foydalanuvchilar: {0}
• Saqlanish darajasi: {0}%

🦷 <b>Stomatologlar:</b>
• Yangi arizalar: {0}
• Tasdiqlangan: {0}
• Faol obunalar: {0}

📅 <b>Qabullar:</b>
• Jami: {0}
• Yakunlangan: {0}
• O'rtacha kunlik: {0}

💰 <b>Moliyaviy ko'rsatkichlar:</b>
• Jami daromad: {0} so'm
• O'rtacha kunlik: {0} so'm
• O'sish: +{0}%"""

    def _get_statistics_keyboard(self, language: str = 'uz'):
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            general_btn = types.InlineKeyboardButton("📊 Umumiy", callback_data="admin_general_stats")
            users_btn = types.InlineKeyboardButton("👥 Foydalanuvchilar", callback_data="admin_user_stats")
            dentists_btn = types.InlineKeyboardButton("🦷 Stomatologlar", callback_data="admin_dentist_stats")
            appointments_btn = types.InlineKeyboardButton("📅 Qabullar", callback_data="admin_appointment_stats")
            payments_btn = types.InlineKeyboardButton("💰 To'lovlar", callback_data="admin_payment_stats")
            
            daily_btn = types.InlineKeyboardButton("📈 Kunlik", callback_data="admin_daily_report")
            weekly_btn = types.InlineKeyboardButton("📊 Haftalik", callback_data="admin_weekly_report")
            monthly_btn = types.InlineKeyboardButton("📋 Oylik", callback_data="admin_monthly_report")
        else:
            general_btn = types.InlineKeyboardButton("📊 Общая", callback_data="admin_general_stats")
            users_btn = types.InlineKeyboardButton("👥 Пользователи", callback_data="admin_user_stats")
            dentists_btn = types.InlineKeyboardButton("🦷 Стоматологи", callback_data="admin_dentist_stats")
            appointments_btn = types.InlineKeyboardButton("📅 Записи", callback_data="admin_appointment_stats")
            payments_btn = types.InlineKeyboardButton("💰 Платежи", callback_data="admin_payment_stats")
            
            daily_btn = types.InlineKeyboardButton("📈 Дневной", callback_data="admin_daily_report")
            weekly_btn = types.InlineKeyboardButton("📊 Недельный", callback_data="admin_weekly_report")
            monthly_btn = types.InlineKeyboardButton("📋 Месячный", callback_data="admin_monthly_report")
        
        keyboard.add(general_btn, users_btn)
        keyboard.add(dentists_btn, appointments_btn)
        keyboard.add(payments_btn)
        keyboard.add(daily_btn, weekly_btn)
        keyboard.add(monthly_btn)
        
        return keyboard

    def _get_back_to_stats_keyboard(self, language: str = 'uz'):
        keyboard = types.InlineKeyboardMarkup()
        
        back_text = "🔙 Statistikaga" if language == 'uz' else "🔙 К статистике"
        back_btn = types.InlineKeyboardButton(back_text, callback_data="admin_statistics_menu")
        keyboard.add(back_btn)
        
        return keyboard


# Statistics callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('admin_stats_'))
def handle_statistics_menu_wrapper(call):
    handler = AdminStatisticsHandler()
    handler.handle_statistics_menu(call)

# User stats callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('stats_users'))
def handle_user_stats_wrapper(call):
    handler = AdminStatisticsHandler()
    handler.handle_user_stats(call)

# Dentist stats callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('stats_dentists'))
def handle_dentist_stats_wrapper(call):
    handler = AdminStatisticsHandler()
    handler.handle_dentist_stats(call)

# Appointment stats callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('stats_appointments'))
def handle_appointment_stats_wrapper(call):
    handler = AdminStatisticsHandler()
    handler.handle_appointment_stats(call)