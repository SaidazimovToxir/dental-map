from telebot import types
from datetime import datetime, timedelta
from app.config.database import get_db_session
from app.presentation.handlers.base_handler import BaseHandler
from app.presentation.keyboards.user.appointment_keyboard import AppointmentKeyboard
from app.presentation.texts.uzbek.user_texts import UserTextsUz
from app.presentation.texts.russian.user_texts import UserTextsRu
from app.core.services import AppointmentService, DentistService, NotificationService
from app.core.models.appointment import AppointmentTypeEnum
from app.core.utils.enums import UserStateEnum
from app.core.utils.constants import CallbackPrefix, Emojis
from app.core.utils.helpers import format_datetime, generate_appointment_slots
from app.config.bot_config import bot

class AppointmentHandler(BaseHandler):
    def __init__(self):
        super().__init__()
        self.appointment_keyboard = AppointmentKeyboard()
        self.texts_uz = UserTextsUz()
        self.texts_ru = UserTextsRu()

    def handle_book_appointment(self, call: types.CallbackQuery):
        """Handle appointment booking start"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse dentist ID
                dentist_id = int(call.data.split('_')[1])  # book_123
                
                dentist_service = self.get_dentist_service(db)
                dentist = dentist_service.get_by_id(dentist_id)
                
                if not dentist or not dentist.is_available:
                    self.answer_callback_query(call.id, "Bu stomatolog hozir mavjud emas", show_alert=True)
                    return
                
                # Save dentist ID to user data
                self.update_user_data(user.telegram_id, 'booking_dentist_id', dentist_id)
                self.set_user_state(user.telegram_id, UserStateEnum.BOOKING_APPOINTMENT.value)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Show available dates
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_dentist_schedule_message(dentist.full_name),
                    reply_markup=self.appointment_keyboard.get_date_selection_keyboard(dentist_id, user.language)
                )
                
                self.log_user_action(user.telegram_id, f"APPOINTMENT_BOOKING_STARTED_{dentist_id}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "book_appointment")

    def handle_date_selection(self, call: types.CallbackQuery):
        """Handle appointment date selection"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse date
                date_str = call.data.split('_')[1]  # date_20241201
                selected_date = datetime.strptime(date_str, '%Y%m%d').date()
                
                user_data = self.get_user_data(user.telegram_id)
                dentist_id = user_data.get('booking_dentist_id')
                
                if not dentist_id:
                    self.answer_callback_query(call.id, "Xatolik: stomatolog tanlanmagan", show_alert=True)
                    return
                
                # Save selected date
                self.update_user_data(user.telegram_id, 'booking_date', date_str)
                
                # Get available time slots for the date
                appointment_service = AppointmentService(db)
                available_slots = self._get_available_time_slots(appointment_service, dentist_id, selected_date)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                if not available_slots:
                    self.edit_message(
                        chat_id=call.message.chat.id,
                        message_id=call.message.message_id,
                        text=texts.get_no_available_slots_message(),
                        reply_markup=self.appointment_keyboard.get_date_selection_keyboard(dentist_id, user.language)
                    )
                    return
                
                # Show available time slots
                date_text = selected_date.strftime('%Y-%m-%d')
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=f"📅 <b>{date_text}</b>\n\nBo'sh vaqtlarni tanlang:",
                    reply_markup=self.appointment_keyboard.get_time_selection_keyboard(
                        available_slots, dentist_id, date_str, user.language
                    )
                )
                
                self.log_user_action(user.telegram_id, f"APPOINTMENT_DATE_SELECTED_{date_str}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "date_selection")

    def handle_time_selection(self, call: types.CallbackQuery):
        """Handle appointment time selection"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse time
                time_str = call.data.split('_')[1]  # time_1400
                hour = int(time_str[:2])
                minute = int(time_str[2:])
                
                user_data = self.get_user_data(user.telegram_id)
                dentist_id = user_data.get('booking_dentist_id')
                date_str = user_data.get('booking_date')
                
                if not dentist_id or not date_str:
                    self.answer_callback_query(call.id, "Xatolik: ma'lumotlar topilmadi", show_alert=True)
                    return
                
                # Create full datetime
                selected_date = datetime.strptime(date_str, '%Y%m%d').date()
                appointment_datetime = datetime.combine(selected_date, datetime.min.time().replace(hour=hour, minute=minute))
                
                # Save selected time
                self.update_user_data(user.telegram_id, 'booking_datetime', appointment_datetime.isoformat())
                self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_PATIENT_INFO.value)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Ask for patient name
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_patient_name_request(),
                    reply_markup=None
                )
                
                # Send cancel keyboard
                self.send_message(
                    chat_id=call.message.chat.id,
                    text="Jarayonni bekor qilish uchun 'Bekor qilish' tugmasini bosing:",
                    reply_markup=self._get_cancel_keyboard(user.language)
                )
                
                self.log_user_action(user.telegram_id, f"APPOINTMENT_TIME_SELECTED_{time_str}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "time_selection")

    def handle_patient_name_input(self, message: types.Message):
        """Handle patient name input"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                
                state = self.get_user_state(user.telegram_id)
                if state != UserStateEnum.AWAITING_PATIENT_INFO.value:
                    return
                
                patient_name = message.text.strip()
                
                if len(patient_name) < 2 or len(patient_name) > 100:
                    texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                    self.send_message(
                        chat_id=message.chat.id,
                        text=texts.get_invalid_input_message()
                    )
                    return
                
                # Save patient name
                self.update_user_data(user.telegram_id, 'patient_name', patient_name)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Ask for age
                self.send_message(
                    chat_id=message.chat.id,
                    text=texts.get_patient_age_request()
                )
                
                self.log_user_action(user.telegram_id, "PATIENT_NAME_PROVIDED")

        except Exception as e:
            self.handle_error(e, message.from_user.id, "patient_name_input")

    def handle_patient_age_input(self, message: types.Message):
        """Handle patient age input"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                
                state = self.get_user_state(user.telegram_id)
                if state != UserStateEnum.AWAITING_PATIENT_INFO.value:
                    return
                
                # Check if age is provided
                try:
                    age = int(message.text.strip())
                    if age < 1 or age > 120:
                        raise ValueError("Invalid age range")
                except ValueError:
                    texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                    self.send_message(
                        chat_id=message.chat.id,
                        text="Iltimos, yoshingizni raqamda kiriting (1-120):"
                    )
                    return
                
                # Save age
                self.update_user_data(user.telegram_id, 'patient_age', age)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Ask for complaint (optional)
                self.send_message(
                    chat_id=message.chat.id,
                    text=texts.get_complaint_request(),
                    reply_markup=self.appointment_keyboard.get_skip_complaint_keyboard(user.language)
                )
                
                self.log_user_action(user.telegram_id, "PATIENT_AGE_PROVIDED")

        except Exception as e:
            self.handle_error(e, message.from_user.id, "patient_age_input")

    def handle_complaint_input(self, message: types.Message):
        """Handle complaint input"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                
                state = self.get_user_state(user.telegram_id)
                if state != UserStateEnum.AWAITING_PATIENT_INFO.value:
                    return
                
                complaint = message.text.strip() if message.text else ""
                
                # Save complaint
                self.update_user_data(user.telegram_id, 'complaint', complaint)
                
                # Show appointment confirmation
                self._show_appointment_confirmation(message.chat.id, user)
                
                self.log_user_action(user.telegram_id, "COMPLAINT_PROVIDED")

        except Exception as e:
            self.handle_error(e, message.from_user.id, "complaint_input")

    def handle_skip_complaint(self, call: types.CallbackQuery):
        """Handle skip complaint"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Save empty complaint
                self.update_user_data(user.telegram_id, 'complaint', "")
                
                # Show appointment confirmation
                self._show_appointment_confirmation(call.message.chat.id, user)
                
                self.log_user_action(user.telegram_id, "COMPLAINT_SKIPPED")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "skip_complaint")

    def handle_appointment_confirmation(self, call: types.CallbackQuery):
        """Handle appointment confirmation"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                confirm = call.data == "confirm_appointment"
                
                if not confirm:
                    # Cancel appointment
                    self.clear_user_data(user.telegram_id)
                    self.clear_user_state(user.telegram_id)
                    
                    texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                    self.edit_message(
                        chat_id=call.message.chat.id,
                        message_id=call.message.message_id,
                        text=texts.get_cancelled_message()
                    )
                    return
                
                # Create appointment
                user_data = self.get_user_data(user.telegram_id)
                
                appointment_service = AppointmentService(db)
                dentist_service = self.get_dentist_service(db)
                
                dentist_id = user_data.get('booking_dentist_id')
                appointment_datetime = datetime.fromisoformat(user_data.get('booking_datetime'))
                patient_name = user_data.get('patient_name')
                patient_age = user_data.get('patient_age')
                complaint = user_data.get('complaint', '')
                
                # Check if time slot is still available
                if not appointment_service.can_book_appointment(dentist_id, appointment_datetime):
                    self.answer_callback_query(call.id, "Bu vaqt band qilingan", show_alert=True)
                    self.clear_user_data(user.telegram_id)
                    self.clear_user_state(user.telegram_id)
                    return
                
                # Create appointment
                appointment = appointment_service.create_appointment(
                    user_id=user.id,
                    dentist_id=dentist_id,
                    appointment_date=appointment_datetime,
                    patient_name=patient_name,
                    patient_phone=user.phone_number,
                    patient_age=patient_age,
                    appointment_type=AppointmentTypeEnum.CONSULTATION,
                    complaint=complaint
                )
                
                # Get dentist info
                dentist = dentist_service.get_by_id(dentist_id)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Send success message
                success_message = texts.get_appointment_success_message(
                    dentist_name=dentist.full_name,
                    date_time=format_datetime(appointment_datetime)
                )
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=success_message,
                    reply_markup=self.appointment_keyboard.get_appointment_actions_keyboard(
                        appointment.id, user.language
                    )
                )
                
                # Clear user data and state
                self.clear_user_data(user.telegram_id)
                self.clear_user_state(user.telegram_id)
                
                # Create notification for dentist
                notification_service = NotificationService(db)
                notification_service.create_notification(
                    title="Yangi qabul so'rovi",
                    message=f"Yangi qabul: {patient_name} - {format_datetime(appointment_datetime)}",
                    notification_type="appointment_request",
                    target_type="dentist",
                    dentist_id=dentist_id
                )
                
                self.log_user_action(
                    user.telegram_id, 
                    f"APPOINTMENT_CREATED_{appointment.id}",
                    f"dentist={dentist_id}, datetime={appointment_datetime}"
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "appointment_confirmation")

    def _show_appointment_confirmation(self, chat_id: int, user):
        """Show appointment confirmation details"""
        try:
            user_data = self.get_user_data(user.telegram_id)
            
            with get_db_session() as db:
                dentist_service = self.get_dentist_service(db)
                dentist = dentist_service.get_by_id(user_data.get('booking_dentist_id'))
                
                appointment_datetime = datetime.fromisoformat(user_data.get('booking_datetime'))
                
                details = {
                    'dentist_name': dentist.full_name,
                    'datetime': format_datetime(appointment_datetime),
                    'patient_name': user_data.get('patient_name'),
                    'age': user_data.get('patient_age'),
                    'phone': user.phone_number
                }
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.send_message(
                    chat_id=chat_id,
                    text=texts.get_appointment_confirmation_message(details),
                    reply_markup=self.appointment_keyboard.get_confirmation_keyboard(user.language)
                )
                
        except Exception as e:
            self.handle_error(e, user.telegram_id, "_show_appointment_confirmation")

    def _get_available_time_slots(self, appointment_service, dentist_id: int, date):
        """Get available time slots for a dentist on specific date"""
        try:
            start_datetime = datetime.combine(date, datetime.min.time().replace(hour=9))
            end_datetime = datetime.combine(date, datetime.min.time().replace(hour=18))
            
            # Generate hourly slots
            slots = generate_appointment_slots(start_datetime, end_datetime, 60, 9, 18)
            
            # Filter out booked slots
            available_slots = []
            for slot in slots:
                if appointment_service.can_book_appointment(dentist_id, slot):
                    available_slots.append(slot)
            
            return available_slots[:12]  # Limit to 12 slots per day
            
        except Exception as e:
            return []

    def _get_cancel_keyboard(self, language: str):
        """Get cancel keyboard"""
        keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        
        if language == 'uz':
            cancel_btn = types.KeyboardButton("❌ Bekor qilish")
        else:
            cancel_btn = types.KeyboardButton("❌ Отменить")
        
        keyboard.add(cancel_btn)
        return keyboard

# Book appointment
@bot.callback_query_handler(func=lambda call: call.data.startswith('book_appointment_'))
def handle_book_appointment_wrapper(call):
    handler = AppointmentHandler()
    handler.handle_book_appointment(call)

# Select appointment time
@bot.callback_query_handler(func=lambda call: call.data.startswith('select_time_'))
def handle_select_time_wrapper(call):
    handler = AppointmentHandler()
    handler.handle_select_time(call)

# Select appointment date
@bot.callback_query_handler(func=lambda call: call.data.startswith('select_date_'))
def handle_select_date_wrapper(call):
    handler = AppointmentHandler()
    handler.handle_select_date(call)

# Confirm appointment booking
@bot.callback_query_handler(func=lambda call: call.data.startswith('confirm_booking_'))
def handle_confirm_booking_wrapper(call):
    handler = AppointmentHandler()
    handler.handle_confirm_booking(call)

# Cancel appointment booking
@bot.callback_query_handler(func=lambda call: call.data.startswith('cancel_booking_'))
def handle_cancel_booking_wrapper(call):
    handler = AppointmentHandler()
    handler.handle_cancel_booking(call)