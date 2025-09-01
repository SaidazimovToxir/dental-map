from telebot import types
from datetime import datetime, timedelta
from app.config.database import get_db_session
from app.presentation.handlers.base_handler import BaseHandler
from app.core.services import DentistService, AppointmentService, NotificationService
from app.core.models.appointment import AppointmentStatusEnum
from app.core.utils.constants import Emojis
from app.core.utils.helpers import format_datetime
from app.config.bot_config import bot


class DentistAppointmentHandler(BaseHandler):
    def __init__(self):
        super().__init__()

    def handle_dentist_appointments(self, message: types.Message):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_telegram_id(message.from_user.id)
                
                if not dentist:
                    self.send_message(message.chat.id, "❌ Siz stomatolog sifatida ro'yxatdan o'tmagansiz")
                    return
                
                self._show_appointments(message.chat.id, None, dentist, db)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "dentist_appointments")

    def handle_dentist_appointments_callback(self, call: types.CallbackQuery):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_telegram_id(call.from_user.id)
                
                if not dentist:
                    self.answer_callback_query(call.id, "Siz stomatolog sifatida ro'yxatdan o'tmagansiz", show_alert=True)
                    return
                
                self._show_appointments(call.message.chat.id, call.message.message_id, dentist, db)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "dentist_appointments_callback")

    def handle_pending_appointments(self, call: types.CallbackQuery):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                appointment_service = AppointmentService(db)
                dentist = dentist_service.get_by_telegram_id(call.from_user.id)
                
                pending_appointments = appointment_service.get_dentist_appointments(
                    dentist.id, 
                    status=AppointmentStatusEnum.PENDING
                )
                
                if not pending_appointments:
                    self.edit_message(
                        call.message.chat.id,
                        call.message.message_id,
                        "📋 Kutilayotgan qabullar\n\n❌ Hech qanday yangi qabul yo'q",
                        reply_markup=self._get_back_to_appointments_keyboard()
                    )
                    return
                
                appointments_text = "📋 <b>Kutilayotgan qabullar</b>\n\n"
                
                for apt in pending_appointments[:10]:  # Show max 10
                    appointments_text += f"🕐 {format_datetime(apt.appointment_date)}\n"
                    appointments_text += f"👤 {apt.user.full_name or 'Noma\'lum'}\n"
                    appointments_text += f"📞 {apt.user.phone_number}\n\n"
                
                self.edit_message(
                    call.message.chat.id,
                    call.message.message_id,
                    appointments_text,
                    reply_markup=self._get_pending_appointments_keyboard(pending_appointments)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "pending_appointments")

    def handle_view_appointment(self, call: types.CallbackQuery):
        try:
            appointment_id = int(call.data.split('_')[2])  # view_appointment_123
            
            with get_db_session() as db:
                appointment_service = AppointmentService(db)
                appointment = appointment_service.get_by_id(appointment_id)
                
                if not appointment:
                    self.answer_callback_query(call.id, "Qabul topilmadi", show_alert=True)
                    return
                
                self._show_appointment_details(call.message.chat.id, call.message.message_id, appointment)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "view_appointment")

    def handle_approve_appointment(self, call: types.CallbackQuery):
        try:
            appointment_id = int(call.data.split('_')[2])  # approve_appointment_123
            
            with get_db_session() as db:
                appointment_service = AppointmentService(db)
                notification_service = NotificationService(db)
                
                appointment = appointment_service.approve_appointment(appointment_id)
                
                if appointment:
                    # Notify user
                    notification_service.notify_appointment_approved(appointment)
                    
                    self.edit_message(
                        call.message.chat.id,
                        call.message.message_id,
                        "✅ Qabul tasdiqlandi va mijozga xabar yuborildi",
                        reply_markup=self._get_back_to_appointments_keyboard()
                    )
                else:
                    self.answer_callback_query(call.id, "Qabulni tasdiqlashda xatolik", show_alert=True)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "approve_appointment")

    def handle_reject_appointment(self, call: types.CallbackQuery):
        try:
            appointment_id = int(call.data.split('_')[2])  # reject_appointment_123
            
            self.update_user_data(call.from_user.id, 'rejecting_appointment_id', appointment_id)
            
            self.edit_message(
                call.message.chat.id,
                call.message.message_id,
                "📝 Rad etish sababini kiriting:",
                reply_markup=self._get_rejection_reasons_keyboard()
            )
            
            self.set_user_state(call.from_user.id, "AWAITING_REJECTION_REASON")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "reject_appointment")

    def handle_rejection_reason(self, call: types.CallbackQuery):
        try:
            reason = call.data.split('_')[2]  # reason_busy or reason_custom
            
            user_data = self.get_user_data(call.from_user.id)
            appointment_id = user_data.get('rejecting_appointment_id')
            
            if not appointment_id:
                self.answer_callback_query(call.id, "Xatolik", show_alert=True)
                return
            
            if reason == "custom":
                self.edit_message(
                    call.message.chat.id,
                    call.message.message_id,
                    "✍️ Rad etish sababini yozing:",
                    reply_markup=None
                )
                self.set_user_state(call.from_user.id, "AWAITING_CUSTOM_REJECTION")
                return
            
            reason_texts = {
                'busy': 'Tanlangan vaqt band',
                'unavailable': 'Ushbu kun mavjud emas',
                'emergency': 'Favqulodda holat',
                'sick': 'Kasallik'
            }
            
            reason_text = reason_texts.get(reason, 'Boshqa sabab')
            self._complete_rejection(call.message.chat.id, call.message.message_id, 
                                   call.from_user.id, appointment_id, reason_text)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "rejection_reason")

    def handle_custom_rejection_reason(self, message: types.Message):
        try:
            if not self.check_user_state(message.from_user.id, "AWAITING_CUSTOM_REJECTION"):
                return
            
            reason = message.text.strip()
            if len(reason) < 5:
                self.send_message(message.chat.id, "❌ Sabab juda qisqa")
                return
            
            user_data = self.get_user_data(message.from_user.id)
            appointment_id = user_data.get('rejecting_appointment_id')
            
            if appointment_id:
                self._complete_rejection(message.chat.id, None, message.from_user.id, 
                                       appointment_id, reason)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "custom_rejection_reason")

    def handle_reschedule_appointment(self, call: types.CallbackQuery):
        try:
            appointment_id = int(call.data.split('_')[2])  # reschedule_appointment_123
            
            self.update_user_data(call.from_user.id, 'rescheduling_appointment_id', appointment_id)
            
            # Show available dates for rescheduling
            dates = self._generate_available_dates(14)
            
            self.edit_message(
                call.message.chat.id,
                call.message.message_id,
                "📅 Yangi sana tanlang:",
                reply_markup=self._get_reschedule_dates_keyboard(dates)
            )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "reschedule_appointment")

    def handle_complete_appointment(self, call: types.CallbackQuery):
        try:
            appointment_id = int(call.data.split('_')[2])  # complete_appointment_123
            
            with get_db_session() as db:
                appointment_service = AppointmentService(db)
                notification_service = NotificationService(db)
                
                appointment = appointment_service.complete_appointment(appointment_id)
                
                if appointment:
                    # Notify user to rate
                    notification_service.notify_appointment_completed(appointment)
                    
                    self.edit_message(
                        call.message.chat.id,
                        call.message.message_id,
                        "✅ Qabul yakunlandi. Mijozga baho berish uchun xabar yuborildi",
                        reply_markup=self._get_back_to_appointments_keyboard()
                    )
                else:
                    self.answer_callback_query(call.id, "Qabulni yakunlashda xatolik", show_alert=True)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "complete_appointment")

    def handle_today_appointments(self, call: types.CallbackQuery):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                appointment_service = AppointmentService(db)
                dentist = dentist_service.get_by_telegram_id(call.from_user.id)
                
                today = datetime.now().date()
                today_appointments = appointment_service.get_dentist_daily_appointments(
                    dentist.id, today
                )
                
                if not today_appointments:
                    self.edit_message(
                        call.message.chat.id,
                        call.message.message_id,
                        f"📅 <b>Bugungi qabullar</b>\n\n❌ Bugun qabullar yo'q",
                        reply_markup=self._get_back_to_appointments_keyboard()
                    )
                    return
                
                appointments_text = f"📅 <b>Bugungi qabullar</b>\n\n"
                
                for apt in today_appointments:
                    status_emoji = self._get_status_emoji(apt.status)
                    appointments_text += f"{status_emoji} {apt.appointment_date.strftime('%H:%M')}\n"
                    appointments_text += f"👤 {apt.user.full_name or 'Noma\'lum'}\n"
                    appointments_text += f"📞 {apt.user.phone_number}\n\n"
                
                self.edit_message(
                    call.message.chat.id,
                    call.message.message_id,
                    appointments_text,
                    reply_markup=self._get_today_appointments_keyboard(today_appointments)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "today_appointments")

    def _show_appointments(self, chat_id: int, message_id: int, dentist, db):
        try:
            appointment_service = AppointmentService(db)
            
            # Get appointment counts
            pending_count = appointment_service.get_dentist_appointments_count(
                dentist.id, AppointmentStatusEnum.PENDING
            )
            today_count = appointment_service.get_dentist_daily_appointments_count(
                dentist.id, datetime.now().date()
            )
            total_count = appointment_service.get_dentist_appointments_count(dentist.id)
            
            appointments_text = f"""📅 <b>Qabullar boshqaruvi</b>

📊 <b>Statistika:</b>
• Kutilayotgan: {pending_count}
• Bugungi qabullar: {today_count}
• Jami qabullar: {total_count}

Kerakli bo'limni tanlang:"""

            keyboard = self._get_appointments_keyboard(pending_count, today_count)
            
            if message_id:
                self.edit_message(chat_id, message_id, appointments_text, keyboard)
            else:
                self.send_message(chat_id, appointments_text, keyboard)

        except Exception as e:
            self.handle_error(e, None, "_show_appointments")

    def _show_appointment_details(self, chat_id: int, message_id: int, appointment):
        try:
            status_emoji = self._get_status_emoji(appointment.status)
            
            details_text = f"""📋 <b>Qabul ma'lumotlari</b>

{status_emoji} <b>Holat:</b> {appointment.status.value}

👤 <b>Mijoz:</b> {appointment.user.full_name or 'Noma\'lum'}
📞 <b>Telefon:</b> {appointment.user.phone_number}
🕐 <b>Vaqt:</b> {format_datetime(appointment.appointment_date)}

📝 <b>Izoh:</b> {appointment.notes or 'Yo\'q'}
📅 <b>Yaratilgan:</b> {format_datetime(appointment.created_at)}"""

            keyboard = self._get_appointment_actions_keyboard(appointment)
            
            self.edit_message(chat_id, message_id, details_text, keyboard)

        except Exception as e:
            self.handle_error(e, None, "_show_appointment_details")

    def _complete_rejection(self, chat_id: int, message_id: int, user_id: int, 
                           appointment_id: int, reason: str):
        try:
            with get_db_session() as db:
                appointment_service = AppointmentService(db)
                notification_service = NotificationService(db)
                
                appointment = appointment_service.reject_appointment(appointment_id, reason)
                
                if appointment:
                    # Notify user
                    notification_service.notify_appointment_rejected(appointment, reason)
                    
                    success_text = f"❌ Qabul rad etildi\n\nSabab: {reason}\n\nMijozga xabar yuborildi"
                    keyboard = self._get_back_to_appointments_keyboard()
                    
                    if message_id:
                        self.edit_message(chat_id, message_id, success_text, keyboard)
                    else:
                        self.send_message(chat_id, success_text, keyboard)
                
                self.clear_user_state(user_id)
                self.clear_user_data(user_id)

        except Exception as e:
            self.handle_error(e, user_id, "_complete_rejection")

    def _generate_available_dates(self, days_count: int):
        dates = []
        today = datetime.now().date()
        
        for i in range(1, days_count + 1):
            date = today + timedelta(days=i)
            dates.append(date.isoformat())
        
        return dates

    def _get_status_emoji(self, status: AppointmentStatusEnum) -> str:
        status_emojis = {
            AppointmentStatusEnum.PENDING: "⏳",
            AppointmentStatusEnum.CONFIRMED: "✅",
            AppointmentStatusEnum.COMPLETED: "🏁",
            AppointmentStatusEnum.CANCELLED: "❌",
            AppointmentStatusEnum.REJECTED: "🚫"
        }
        return status_emojis.get(status, "❓")

    def _get_appointments_keyboard(self, pending_count: int, today_count: int):
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        pending_btn = types.InlineKeyboardButton(
            f"⏳ Kutilayotgan ({pending_count})", 
            callback_data="pending_appointments"
        )
        today_btn = types.InlineKeyboardButton(
            f"📅 Bugun ({today_count})", 
            callback_data="today_appointments"
        )
        history_btn = types.InlineKeyboardButton("📋 Tarix", callback_data="appointments_history")
        back_btn = types.InlineKeyboardButton("🔙 Orqaga", callback_data="dentist_profile")
        
        keyboard.add(pending_btn, today_btn)
        keyboard.add(history_btn)
        keyboard.add(back_btn)
        
        return keyboard

    def _get_pending_appointments_keyboard(self, appointments: list):
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        
        for apt in appointments[:5]:  # Max 5 buttons
            btn_text = f"🕐 {apt.appointment_date.strftime('%H:%M')} - {apt.user.full_name or 'Noma\'lum'}"
            btn = types.InlineKeyboardButton(
                btn_text,
                callback_data=f"view_appointment_{apt.id}"
            )
            keyboard.add(btn)
        
        back_btn = types.InlineKeyboardButton("🔙 Orqaga", callback_data="dentist_appointments")
        keyboard.add(back_btn)
        
        return keyboard

    def _get_today_appointments_keyboard(self, appointments: list):
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        
        for apt in appointments[:5]:  # Max 5 buttons
            status_emoji = self._get_status_emoji(apt.status)
            btn_text = f"{status_emoji} {apt.appointment_date.strftime('%H:%M')} - {apt.user.full_name or 'Noma\'lum'}"
            btn = types.InlineKeyboardButton(
                btn_text,
                callback_data=f"view_appointment_{apt.id}"
            )
            keyboard.add(btn)
        
        back_btn = types.InlineKeyboardButton("🔙 Orqaga", callback_data="dentist_appointments")
        keyboard.add(back_btn)
        
        return keyboard

    def _get_appointment_actions_keyboard(self, appointment):
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if appointment.status == AppointmentStatusEnum.PENDING:
            approve_btn = types.InlineKeyboardButton(
                "✅ Tasdiqlash", 
                callback_data=f"approve_appointment_{appointment.id}"
            )
            reject_btn = types.InlineKeyboardButton(
                "❌ Rad etish", 
                callback_data=f"reject_appointment_{appointment.id}"
            )
            keyboard.add(approve_btn, reject_btn)
            
        elif appointment.status == AppointmentStatusEnum.CONFIRMED:
            complete_btn = types.InlineKeyboardButton(
                "🏁 Yakunlash", 
                callback_data=f"complete_appointment_{appointment.id}"
            )
            reschedule_btn = types.InlineKeyboardButton(
                "📅 Vaqtini o'zgartirish", 
                callback_data=f"reschedule_appointment_{appointment.id}"
            )
            keyboard.add(complete_btn, reschedule_btn)
        
        back_btn = types.InlineKeyboardButton("🔙 Orqaga", callback_data="dentist_appointments")
        keyboard.add(back_btn)
        
        return keyboard

    def _get_rejection_reasons_keyboard(self):
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        reasons = [
            ("⏰ Vaqt band", "reason_busy"),
            ("📅 Kun mavjud emas", "reason_unavailable"),
            ("🚨 Favqulodda holat", "reason_emergency"),
            ("🤒 Kasallik", "reason_sick"),
            ("✍️ Boshqa sabab", "reason_custom")
        ]
        
        for text, callback in reasons:
            btn = types.InlineKeyboardButton(text, callback_data=callback)
            keyboard.add(btn)
        
        return keyboard

    def _get_reschedule_dates_keyboard(self, dates: list):
        keyboard = types.InlineKeyboardMarkup(row_width=3)
        
        buttons = []
        for date_str in dates[:15]:  # Max 15 dates
            date_obj = datetime.fromisoformat(date_str).date()
            day_name = date_obj.strftime('%d.%m')
            
            btn = types.InlineKeyboardButton(
                day_name,
                callback_data=f"reschedule_date_{date_str}"
            )
            buttons.append(btn)
        
        # Add buttons in rows of 3
        for i in range(0, len(buttons), 3):
            row = buttons[i:i+3]
            keyboard.row(*row)
        
        back_btn = types.InlineKeyboardButton("🔙 Orqaga", callback_data="dentist_appointments")
        keyboard.add(back_btn)
        
        return keyboard

    def _get_back_to_appointments_keyboard(self):
        keyboard = types.InlineKeyboardMarkup()
        back_btn = types.InlineKeyboardButton("🔙 Qabullar", callback_data="dentist_appointments")
        keyboard.add(back_btn)
        return keyboard


# Dentist appointments command  
@bot.message_handler(commands=['dentist_appointments', 'my_patients'])
def handle_dentist_appointments_command(message):
    handler = DentistAppointmentHandler()
    handler.handle_dentist_appointments(message)

# Dentist appointment callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('dentist_appointment_'))
def handle_dentist_appointments_callback_wrapper(call):
    handler = DentistAppointmentHandler()
    handler.handle_dentist_appointments_callback(call)

# Confirm patient appointment
@bot.callback_query_handler(func=lambda call: call.data.startswith('confirm_patient_'))
def handle_confirm_patient_appointment_wrapper(call):
    handler = DentistAppointmentHandler()
    handler.handle_confirm_appointment(call)

# Confirm appointment callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('confirm_dentist_appointment_'))
def handle_confirm_dentist_appointment_wrapper(call):
    handler = DentistAppointmentHandler()
    handler.handle_confirm_appointment(call)

# Cancel patient appointment
@bot.callback_query_handler(func=lambda call: call.data.startswith('cancel_patient_'))
def handle_cancel_patient_appointment_wrapper(call):
    handler = DentistAppointmentHandler()
    handler.handle_cancel_appointment(call)

# Complete appointment
@bot.callback_query_handler(func=lambda call: call.data.startswith('complete_appointment_'))
def handle_complete_appointment_wrapper(call):
    handler = DentistAppointmentHandler()
    handler.handle_complete_appointment(call)