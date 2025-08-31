from telebot import types
import pandas as pd
from io import BytesIO
from datetime import datetime
from app.config.database import get_db_session
from app.core.utils.decorators import require_admin_permission
from app.presentation.handlers.admin.auth_handler import AdminAuthHandler
from app.presentation.texts.uzbek.admin_texts import AdminTextsUz
from app.core.services import UserService, DentistService, AppointmentService, PaymentService, ReviewService
from app.core.utils.constants import Emojis
from app.core.utils.logger import get_logger
from app.core.utils.helpers import format_datetime
from app.config.bot_config import bot

logger = get_logger(__name__)


class ExportHandler(AdminAuthHandler):
    def __init__(self):
        super().__init__()
        self.texts = AdminTextsUz()

    @require_admin_permission('export_data')
    def handle_export_menu(self, message: types.Message):
        try:
            admin = self.get_admin_info(message.from_user.id)
            if not admin:
                return
            
            self.send_message(
                chat_id=message.chat.id,
                text=self.texts.get_export_options_message(),
                reply_markup=self._get_export_keyboard(admin.language)
            )

        except Exception as e:
            self.handle_error(e, message.from_user.id, "export_menu")

    @require_admin_permission('export_data')
    def handle_export_users(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            self.edit_message(
                call.message.chat.id,
                call.message.message_id,
                self.texts.get_export_generating_message(),
                reply_markup=None
            )
            
            with get_db_session() as db:
                file_path = self._export_users_data(db)
                
                with open(file_path, 'rb') as file:
                    self.send_document(
                        chat_id=call.message.chat.id,
                        document=file,
                        filename=f"users_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        caption="Foydalanuvchilar eksporti tayyor"
                    )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "export_users")

    @require_admin_permission('export_data')
    def handle_export_dentists(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            self.edit_message(
                call.message.chat.id,
                call.message.message_id,
                self.texts.get_export_generating_message(),
                reply_markup=None
            )
            
            with get_db_session() as db:
                file_path = self._export_dentists_data(db)
                
                with open(file_path, 'rb') as file:
                    self.send_document(
                        chat_id=call.message.chat.id,
                        document=file,
                        filename=f"dentists_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        caption="Stomatologlar eksporti tayyor"
                    )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "export_dentists")

    @require_admin_permission('export_data')
    def handle_export_appointments(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            self.edit_message(
                call.message.chat.id,
                call.message.message_id,
                self.texts.get_export_generating_message(),
                reply_markup=None
            )
            
            with get_db_session() as db:
                file_path = self._export_appointments_data(db)
                
                with open(file_path, 'rb') as file:
                    self.send_document(
                        chat_id=call.message.chat.id,
                        document=file,
                        filename=f"appointments_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        caption="Qabullar eksporti tayyor"
                    )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "export_appointments")

    @require_admin_permission('export_data')
    def handle_export_payments(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            self.edit_message(
                call.message.chat.id,
                call.message.message_id,
                self.texts.get_export_generating_message(),
                reply_markup=None
            )
            
            with get_db_session() as db:
                file_path = self._export_payments_data(db)
                
                with open(file_path, 'rb') as file:
                    self.send_document(
                        chat_id=call.message.chat.id,
                        document=file,
                        filename=f"payments_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        caption="To'lovlar eksporti tayyor"
                    )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "export_payments")

    @require_admin_permission('export_data')
    def handle_export_reviews(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            self.edit_message(
                call.message.chat.id,
                call.message.message_id,
                self.texts.get_export_generating_message(),
                reply_markup=None
            )
            
            with get_db_session() as db:
                file_path = self._export_reviews_data(db)
                
                with open(file_path, 'rb') as file:
                    self.send_document(
                        chat_id=call.message.chat.id,
                        document=file,
                        filename=f"reviews_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        caption="Sharhlar eksporti tayyor"
                    )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "export_reviews")

    def _export_users_data(self, db) -> str:
        user_service = UserService(db)
        users = user_service.get_all_for_export()
        
        data = []
        for user in users:
            data.append({
                'ID': user.id,
                'Telegram ID': user.telegram_id,
                'Ism-familiya': user.full_name or '',
                'Username': user.telegram_username or '',
                'Telefon': user.phone_number or '',
                'Viloyat': user.region or '',
                'Tuman': user.district or '',
                'Til': user.language or 'uz',
                'Yosh': user.age_range or '',
                'Jins': user.gender.value if user.gender else '',
                'Ro\'yxatdan o\'tgan': format_datetime(user.created_at),
                'Oxirgi faollik': format_datetime(user.updated_at) if user.updated_at else '',
                'Holat': 'Faol' if user.is_active else 'Nofaol'
            })
        
        df = pd.DataFrame(data)
        
        file_path = f"/tmp/users_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        df.to_excel(file_path, index=False, engine='openpyxl')
        
        return file_path

    def _export_dentists_data(self, db) -> str:
        dentist_service = DentistService(db)
        dentists = dentist_service.get_all_for_export()
        
        data = []
        for dentist in dentists:
            data.append({
                'ID': dentist.id,
                'Telegram ID': dentist.telegram_id,
                'Ism-familiya': dentist.full_name,
                'Telefon': dentist.phone_number,
                'Mutaxassisligi': dentist.specialization.value,
                'Tajriba': f"{dentist.experience_years} yil",
                'Klinika': dentist.clinic_name,
                'Manzil': dentist.clinic_address,
                'Viloyat': dentist.region,
                'Tuman': dentist.district,
                'Ish vaqti': dentist.working_hours_type.value,
                'Holat': dentist.status.value,
                'Premium': 'Ha' if dentist.is_premium else 'Yo\'q',
                'Reyting': dentist.average_rating or 0,
                'Qabullar soni': dentist.appointments_count or 0,
                'Ro\'yxatdan o\'tgan': format_datetime(dentist.created_at),
                'Tasdiqlangan': format_datetime(dentist.approved_at) if dentist.approved_at else ''
            })
        
        df = pd.DataFrame(data)
        
        file_path = f"/tmp/dentists_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        df.to_excel(file_path, index=False, engine='openpyxl')
        
        return file_path

    def _export_appointments_data(self, db) -> str:
        appointment_service = AppointmentService(db)
        appointments = appointment_service.get_all_for_export()
        
        data = []
        for appointment in appointments:
            data.append({
                'ID': appointment.id,
                'Foydalanuvchi': appointment.user.full_name or '',
                'Foydalanuvchi telefon': appointment.user.phone_number or '',
                'Stomatolog': appointment.dentist.full_name,
                'Klinika': appointment.dentist.clinic_name,
                'Sana va vaqt': format_datetime(appointment.appointment_date),
                'Holat': appointment.status.value,
                'Izoh': appointment.notes or '',
                'Yaratilgan': format_datetime(appointment.created_at),
                'Yangilangan': format_datetime(appointment.updated_at) if appointment.updated_at else ''
            })
        
        df = pd.DataFrame(data)
        
        file_path = f"/tmp/appointments_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        df.to_excel(file_path, index=False, engine='openpyxl')
        
        return file_path

    def _export_payments_data(self, db) -> str:
        payment_service = PaymentService(db)
        payments = payment_service.get_all_for_export()
        
        data = []
        for payment in payments:
            data.append({
                'ID': payment.id,
                'Stomatolog': payment.dentist.full_name,
                'Summa': payment.amount,
                'Valyuta': payment.currency,
                'Holat': payment.status.value,
                'To\'lov usuli': payment.payment_method,
                'Tranzaksiya ID': payment.transaction_id or '',
                'Yaratilgan': format_datetime(payment.created_at),
                'To\'langan': format_datetime(payment.paid_at) if payment.paid_at else '',
                'Obuna boshi': format_datetime(payment.subscription_start) if payment.subscription_start else '',
                'Obuna oxiri': format_datetime(payment.subscription_end) if payment.subscription_end else ''
            })
        
        df = pd.DataFrame(data)
        
        file_path = f"/tmp/payments_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        df.to_excel(file_path, index=False, engine='openpyxl')
        
        return file_path

    def _export_reviews_data(self, db) -> str:
        review_service = ReviewService(db)
        reviews = review_service.get_all_for_export()
        
        data = []
        for review in reviews:
            data.append({
                'ID': review.id,
                'Foydalanuvchi': review.user.full_name or '',
                'Stomatolog': review.dentist.full_name,
                'Baho': review.rating,
                'Izoh': review.comment or '',
                'Holat': 'Ko\'rsatilgan' if review.is_visible else 'Yashirilgan',
                'Yaratilgan': format_datetime(review.created_at),
                'Yangilangan': format_datetime(review.updated_at) if review.updated_at else ''
            })
        
        df = pd.DataFrame(data)
        
        file_path = f"/tmp/reviews_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        df.to_excel(file_path, index=False, engine='openpyxl')
        
        return file_path

    def _get_export_keyboard(self, language: str = 'uz'):
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            users_btn = types.InlineKeyboardButton("👥 Foydalanuvchilar", callback_data="export_users")
            dentists_btn = types.InlineKeyboardButton("🦷 Stomatologlar", callback_data="export_dentists")
            appointments_btn = types.InlineKeyboardButton("📅 Qabullar", callback_data="export_appointments")
            payments_btn = types.InlineKeyboardButton("💰 To'lovlar", callback_data="export_payments")
            reviews_btn = types.InlineKeyboardButton("⭐ Sharhlar", callback_data="export_reviews")
        else:
            users_btn = types.InlineKeyboardButton("👥 Пользователи", callback_data="export_users")
            dentists_btn = types.InlineKeyboardButton("🦷 Стоматологи", callback_data="export_dentists")
            appointments_btn = types.InlineKeyboardButton("📅 Записи", callback_data="export_appointments")
            payments_btn = types.InlineKeyboardButton("💰 Платежи", callback_data="export_payments")
            reviews_btn = types.InlineKeyboardButton("⭐ Отзывы", callback_data="export_reviews")
        
        keyboard.add(users_btn, dentists_btn)
        keyboard.add(appointments_btn, payments_btn)
        keyboard.add(reviews_btn)
        
        return keyboard

# Export callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('admin_export_'))
def handle_export_menu_wrapper(call):
    handler = ExportHandler()
    handler.handle_export_menu(call)

# Export users callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('export_users'))
def handle_export_users_wrapper(call):
    handler = ExportHandler()
    handler.handle_export_users(call)

# Export dentists callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('export_dentists'))
def handle_export_dentists_wrapper(call):
    handler = ExportHandler()
    handler.handle_export_dentists(call)

# Export appointments callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('export_appointments'))
def handle_export_appointments_wrapper(call):
    handler = ExportHandler()
    handler.handle_export_appointments(call)