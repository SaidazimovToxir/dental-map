from telebot import types
from app.config.database import get_db_session
from app.presentation.handlers.base_handler import BaseHandler
from app.presentation.keyboards.user.appointment_keyboard import AppointmentKeyboard
from app.presentation.texts.uzbek.user_texts import UserTextsUz
from app.presentation.texts.russian.user_texts import UserTextsRu
from app.core.services import AppointmentService, ReviewService
from app.core.models.appointment import AppointmentStatusEnum
from app.core.utils.constants import Emojis
from app.core.utils.helpers import format_datetime, get_time_ago
from app.config.bot_config import bot

class MyAppointmentsHandler(BaseHandler):
    def __init__(self):
        super().__init__()
        self.appointment_keyboard = AppointmentKeyboard()
        self.texts_uz = UserTextsUz()
        self.texts_ru = UserTextsRu()

    def handle_my_appointments(self, message: types.Message):
        """Handle my appointments request from message"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                self._show_appointments_list(message.chat.id, None, user, db)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "my_appointments")

    def handle_my_appointments_callback(self, call: types.CallbackQuery):
        """Handle my appointments request from callback"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                self._show_appointments_list(call.message.chat.id, call.message.message_id, user, db)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "my_appointments_callback")

    def handle_view_appointment(self, call: types.CallbackQuery):
        """Handle view specific appointment"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse appointment ID
                appointment_id = int(call.data.split('_')[2])  # view_appointment_123
                
                appointment_service = AppointmentService(db)
                appointment = appointment_service.get_by_id(appointment_id)
                
                if not appointment or appointment.user_id != user.id:
                    self.answer_callback_query(call.id, "Qabul topilmadi", show_alert=True)
                    return
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Build appointment details
                status_text = self._get_status_text(appointment.status, user.language)
                appointment_text = self._build_appointment_detail_text(appointment, texts, status_text)
                
                # Determine available actions
                can_cancel = appointment.can_be_cancelled
                can_review = (
                    appointment.status == AppointmentStatusEnum.COMPLETED and 
                    not self._has_review(db, appointment_id)
                )
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=appointment_text,
                    reply_markup=self.appointment_keyboard.get_appointment_detail_keyboard(
                        appointment_id, can_cancel, can_review, user.language
                    )
                )
                
                self.log_user_action(user.telegram_id, f"APPOINTMENT_VIEWED_{appointment_id}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "view_appointment")

    def handle_cancel_appointment_request(self, call: types.CallbackQuery):
        """Handle appointment cancellation request"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse appointment ID
                appointment_id = int(call.data.split('_')[2])  # cancel_apt_123
                
                appointment_service = AppointmentService(db)
                appointment = appointment_service.get_by_id(appointment_id)
                
                if not appointment or appointment.user_id != user.id:
                    self.answer_callback_query(call.id, "Qabul topilmadi", show_alert=True)
                    return
                
                if not appointment.can_be_cancelled:
                    self.answer_callback_query(call.id, "Bu qabulni bekor qilish mumkin emas", show_alert=True)
                    return
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Show cancellation confirmation
                if user.language == 'uz':
                    confirm_text = (
                        f"{Emojis.WARNING} <b>Qabulni bekor qilish</b>\n\n"
                        f"<b>Stomatolog:</b> Dr. {appointment.dentist.full_name}\n"
                        f"<b>Sana:</b> {format_datetime(appointment.appointment_date)}\n\n"
                        f"Haqiqatan ham bekor qilmoqchimisiz?"
                    )
                else:
                    confirm_text = (
                        f"{Emojis.WARNING} <b>Отмена записи</b>\n\n"
                        f"<b>Стоматолог:</b> Dr. {appointment.dentist.full_name}\n"
                        f"<b>Дата:</b> {format_datetime(appointment.appointment_date)}\n\n"
                        f"Вы действительно хотите отменить?"
                    )
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=confirm_text,
                    reply_markup=self.appointment_keyboard.get_cancel_confirmation_keyboard(
                        appointment_id, user.language
                    )
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "cancel_appointment_request")

    def handle_cancel_appointment_confirm(self, call: types.CallbackQuery):
        """Handle appointment cancellation confirmation"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse appointment ID
                appointment_id = int(call.data.split('_')[2])  # confirm_cancel_123
                
                appointment_service = AppointmentService(db)
                appointment = appointment_service.cancel_appointment(
                    appointment_id, 
                    cancelled_by="user", 
                    reason="Mijoz tomonidan bekor qilindi"
                )
                
                if not appointment:
                    self.answer_callback_query(call.id, "Xatolik yuz berdi", show_alert=True)
                    return
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Show cancellation success
                if user.language == 'uz':
                    success_text = (
                        f"{Emojis.SUCCESS} <b>Qabul bekor qilindi</b>\n\n"
                        f"Sizning qabulingiz muvaffaqiyatli bekor qilindi.\n\n"
                        f"Boshqa vaqtga yozilish uchun stomatolog qidiring."
                    )
                else:
                    success_text = (
                        f"{Emojis.SUCCESS} <b>Запись отменена</b>\n\n"
                        f"Ваша запись успешно отменена.\n\n"
                        f"Найдите стоматолога для записи на другое время."
                    )
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=success_text,
                    reply_markup=self.appointment_keyboard.get_appointment_actions_keyboard(
                        appointment_id, user.language
                    )
                )
                
                self.log_user_action(user.telegram_id, f"APPOINTMENT_CANCELLED_{appointment_id}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "cancel_appointment_confirm")

    def _show_appointments_list(self, chat_id: int, message_id: int, user, db):
        """Show user's appointments list"""
        try:
            appointment_service = AppointmentService(db)
            appointments = appointment_service.get_user_appointments(user.id)
            
            # Filter active appointments (not cancelled or deleted)
            active_appointments = [
                apt for apt in appointments 
                if apt.status not in [AppointmentStatusEnum.CANCELLED] and apt.is_active
            ]
            
            texts = self.texts_uz if user.language == 'uz' else self.texts_ru
            
            if not active_appointments:
                no_appointments_text = texts.get_no_appointments_message()
                
                if message_id:
                    self.edit_message(
                        chat_id=chat_id,
                        message_id=message_id,
                        text=no_appointments_text,
                        reply_markup=self.appointment_keyboard.get_appointment_actions_keyboard(0, user.language)
                    )
                else:
                    self.send_message(
                        chat_id=chat_id,
                        text=no_appointments_text,
                        reply_markup=self.appointment_keyboard.get_appointment_actions_keyboard(0, user.language)
                    )
                return
            
            # Sort appointments by date (upcoming first)
            active_appointments.sort(key=lambda x: x.appointment_date)
            
            appointments_text = texts.get_my_appointments_message()
            
            if message_id:
                self.edit_message(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=appointments_text,
                    reply_markup=self.appointment_keyboard.get_my_appointments_keyboard(
                        active_appointments, user.language
                    )
                )
            else:
                self.send_message(
                    chat_id=chat_id,
                    text=appointments_text,
                    reply_markup=self.appointment_keyboard.get_my_appointments_keyboard(
                        active_appointments, user.language
                    )
                )
            
            self.log_user_action(user.telegram_id, f"APPOINTMENTS_LIST_VIEWED_{len(active_appointments)}")

        except Exception as e:
            self.handle_error(e, user.telegram_id, "_show_appointments_list")

    def _build_appointment_detail_text(self, appointment, texts, status_text: str) -> str:
        """Build detailed appointment text"""
        try:
            appointment_text = (
                f"{Emojis.APPOINTMENT} <b>Qabul tafsilotlari</b>\n\n"
                f"<b>Stomatolog:</b> Dr. {appointment.dentist.full_name}\n"
                f"<b>Klinika:</b> {appointment.dentist.clinic_name}\n"
                f"<b>Sana va vaqt:</b> {format_datetime(appointment.appointment_date)}\n"
                f"<b>Bemor:</b> {appointment.patient_name}\n"
                f"<b>Telefon:</b> {appointment.patient_phone}\n"
            )
            
            if appointment.patient_age:
                appointment_text += f"<b>Yosh:</b> {appointment.patient_age}\n"
            
            if appointment.complaint:
                appointment_text += f"<b>Shikoyat:</b> {appointment.complaint}\n"
            
            appointment_text += f"\n<b>Holat:</b> {status_text}"
            
            # Add creation time
            appointment_text += f"\n<b>Yaratilgan:</b> {get_time_ago(appointment.created_at)}"
            
            # Add additional info based on status
            if appointment.status == AppointmentStatusEnum.CONFIRMED:
                appointment_text += f"\n\n{Emojis.INFO} Belgilangan vaqtda klinikaga boring."
                if appointment.dentist.clinic_address:
                    appointment_text += f"\n📍 <b>Manzil:</b> {appointment.dentist.clinic_address}"
            
            elif appointment.status == AppointmentStatusEnum.PENDING:
                appointment_text += f"\n\n{Emojis.PENDING} Tasdiqlashni kuting. Sizga tez orada xabar beriladi."
            
            return appointment_text
            
        except Exception as e:
            return "Qabul ma'lumotlarini yuklashda xatolik"

    def _get_status_text(self, status: AppointmentStatusEnum, language: str) -> str:
        """Get status text in user's language"""
        if language == 'uz':
            status_mapping = {
                AppointmentStatusEnum.PENDING: f"{Emojis.PENDING} Kutilmoqda",
                AppointmentStatusEnum.CONFIRMED: f"{Emojis.CONFIRMED} Tasdiqlangan",
                AppointmentStatusEnum.REJECTED: f"{Emojis.CANCELLED} Rad etilgan",
                AppointmentStatusEnum.CANCELLED: f"{Emojis.CANCELLED} Bekor qilingan",
                AppointmentStatusEnum.COMPLETED: f"{Emojis.COMPLETED} Yakunlangan",
                AppointmentStatusEnum.NO_SHOW: f"{Emojis.WARNING} Kelmagan"
            }
        else:
            status_mapping = {
                AppointmentStatusEnum.PENDING: f"{Emojis.PENDING} Ожидание",
                AppointmentStatusEnum.CONFIRMED: f"{Emojis.CONFIRMED} Подтверждено",
                AppointmentStatusEnum.REJECTED: f"{Emojis.CANCELLED} Отклонено",
                AppointmentStatusEnum.CANCELLED: f"{Emojis.CANCELLED} Отменено",
                AppointmentStatusEnum.COMPLETED: f"{Emojis.COMPLETED} Завершено",
                AppointmentStatusEnum.NO_SHOW: f"{Emojis.WARNING} Не пришел"
            }
        
        return status_mapping.get(status, "Noma'lum")

    def _has_review(self, db, appointment_id: int) -> bool:
        """Check if appointment already has a review"""
        try:
            review_service = ReviewService(db)
            review = review_service.get_review_by_appointment(appointment_id)
            return review is not None
        except:
            return False

# My appointments command
@bot.message_handler(commands=['appointments', 'my_appointments'])
def handle_my_appointments_command(message):
    handler = MyAppointmentsHandler()
    handler.handle_my_appointments(message)

# My appointments button from main keyboard
@bot.message_handler(func=lambda msg: msg.text and "📅" in msg.text and 
                    ("Qabullarim" in msg.text or "Мои записи" in msg.text))
def handle_my_appointments_button(message):
    handler = MyAppointmentsHandler()
    handler.handle_my_appointments(message)

# My appointments callback
@bot.callback_query_handler(func=lambda call: call.data == "my_appointments")
def handle_my_appointments_callback_wrapper(call):
    handler = MyAppointmentsHandler()
    handler.handle_my_appointments_callback(call)

# View appointment details
@bot.callback_query_handler(func=lambda call: call.data.startswith('view_appointment_'))
def handle_view_appointment_wrapper(call):
    handler = MyAppointmentsHandler()
    handler.handle_view_appointment(call)

# Cancel appointment
@bot.callback_query_handler(func=lambda call: call.data.startswith('cancel_my_appointment_'))
def handle_cancel_my_appointment_wrapper(call):
    handler = MyAppointmentsHandler()
    handler.handle_cancel_appointment(call)

# Reschedule appointment
@bot.callback_query_handler(func=lambda call: call.data.startswith('reschedule_appointment_'))
def handle_reschedule_appointment_wrapper(call):
    handler = MyAppointmentsHandler()
    handler.handle_reschedule_appointment(call)

# Rate dentist after appointment
@bot.callback_query_handler(func=lambda call: call.data.startswith('rate_dentist_'))
def handle_rate_dentist_wrapper(call):
    handler = MyAppointmentsHandler()
    handler.handle_rate_dentist(call)