from telebot import types
from app.config.database import get_db_session
from app.presentation.handlers.base_handler import BaseHandler
from app.presentation.keyboards.user.profile_keyboard import ProfileKeyboard
from app.presentation.keyboards.user.language_keyboard import LanguageKeyboard
from app.presentation.keyboards.user.location_keyboard import LocationKeyboard
from app.presentation.texts.uzbek.user_texts import UserTextsUz
from app.presentation.texts.russian.user_texts import UserTextsRu
from app.core.services import UserService, LocationService
from app.core.utils.enums import UserStateEnum, GenderEnum
from app.core.utils.constants import Emojis
from app.core.utils.validators import PhoneValidator
from app.core.utils.helpers import format_datetime
from app.config.bot_config import bot


class ProfileHandler(BaseHandler):
    def __init__(self):
        super().__init__()
        self.profile_keyboard = ProfileKeyboard()
        self.language_keyboard = LanguageKeyboard()
        self.location_keyboard = LocationKeyboard()
        self.texts_uz = UserTextsUz()
        self.texts_ru = UserTextsRu()

    def handle_user_profile(self, message: types.Message):
        """Handle user profile request from message"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                self._show_profile(message.chat.id, None, user)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "user_profile")

    def handle_user_profile_callback(self, call: types.CallbackQuery):
        """Handle user profile request from callback"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                self._show_profile(call.message.chat.id, call.message.message_id, user)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "user_profile_callback")

    def handle_edit_profile(self, call: types.CallbackQuery):
        """Handle edit profile request"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_edit_profile_message(),
                    reply_markup=self.profile_keyboard.get_edit_profile_keyboard(user.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "edit_profile")

    def handle_edit_name(self, call: types.CallbackQuery):
        """Handle edit name request"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_NAME_EDIT.value)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_name_edit_request_message(user.full_name or ""),
                    reply_markup=self._get_cancel_keyboard(user.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "edit_name")

    def handle_edit_phone(self, call: types.CallbackQuery):
        """Handle edit phone request"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_PHONE_EDIT.value)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_phone_edit_request_message(user.phone_number or ""),
                    reply_markup=self._get_phone_share_keyboard(user.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "edit_phone")

    def handle_edit_location(self, call: types.CallbackQuery):
        """Handle edit location request"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_LOCATION_EDIT.value)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_location_edit_request_message(),
                    reply_markup=self.location_keyboard.get_location_methods_keyboard(user.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "edit_location")

    def handle_edit_age(self, call: types.CallbackQuery):
        """Handle edit age request"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_age_edit_request_message(),
                    reply_markup=self.profile_keyboard.get_age_selection_keyboard(user.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "edit_age")

    def handle_edit_gender(self, call: types.CallbackQuery):
        """Handle edit gender request"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_gender_edit_request_message(),
                    reply_markup=self.profile_keyboard.get_gender_selection_keyboard(user.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "edit_gender")

    def handle_gender_selection(self, call: types.CallbackQuery):
        """Handle gender selection"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                user_service = UserService(db)
                
                gender = call.data.split('_')[1]  # gender_male or gender_female
                gender_enum = GenderEnum.MALE if gender == 'male' else GenderEnum.FEMALE
                
                # Update user gender
                user_service.update_user_info(user.telegram_id, gender=gender_enum)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_gender_updated_message(gender),
                    reply_markup=self.profile_keyboard.get_edit_profile_keyboard(user.language)
                )
                
                self.log_user_action(user.telegram_id, f"GENDER_UPDATED_{gender.upper()}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "gender_selection")

    def handle_age_selection(self, call: types.CallbackQuery):
        """Handle age range selection"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                user_service = UserService(db)
                
                age_range = call.data.replace('age_', '')  # 18_25, 26_35, etc.
                
                # Update user age range
                user_service.update_user_info(user.telegram_id, age_range=age_range)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_age_updated_message(age_range),
                    reply_markup=self.profile_keyboard.get_edit_profile_keyboard(user.language)
                )
                
                self.log_user_action(user.telegram_id, f"AGE_UPDATED_{age_range}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "age_selection")

    def handle_profile_settings(self, call: types.CallbackQuery):
        """Handle profile settings request"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Get user notification settings
                notification_settings = {
                    'appointment_reminders': user.notification_settings.get('appointment_reminders', True) if user.notification_settings else True,
                    'dentist_updates': user.notification_settings.get('dentist_updates', True) if user.notification_settings else True,
                    'system_news': user.notification_settings.get('system_news', True) if user.notification_settings else True
                }
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_profile_settings_message(),
                    reply_markup=self.profile_keyboard.get_profile_settings_keyboard(user.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "profile_settings")

    def handle_change_language(self, call: types.CallbackQuery):
        """Handle language change request"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_language_change_message(),
                    reply_markup=self.language_keyboard.get_language_keyboard()
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "change_language")

    def handle_notification_settings(self, call: types.CallbackQuery):
        """Handle notification settings"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Get current notification settings
                notification_settings = user.notification_settings or {}
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_notification_settings_message(),
                    reply_markup=self.profile_keyboard.get_notification_settings_keyboard(
                        notification_settings, user.language
                    )
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "notification_settings")

    def handle_toggle_notification(self, call: types.CallbackQuery):
        """Handle notification setting toggle"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                user_service = UserService(db)
                
                setting_type = call.data.replace('toggle_', '')
                current_settings = user.notification_settings or {}
                
                # Toggle the setting
                current_settings[setting_type] = not current_settings.get(setting_type, True)
                
                # Update user settings
                user_service.update_notification_settings(user.telegram_id, current_settings)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_notification_settings_message(),
                    reply_markup=self.profile_keyboard.get_notification_settings_keyboard(
                        current_settings, user.language
                    )
                )
                
                self.log_user_action(user.telegram_id, f"NOTIFICATION_TOGGLED_{setting_type.upper()}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "toggle_notification")

    def handle_contact_support(self, call: types.CallbackQuery):
        """Handle contact support request"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_support_contact_message(),
                    reply_markup=self._get_back_to_settings_keyboard(user.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "contact_support")

    def handle_name_input(self, message: types.Message):
        """Handle name input from user"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                user_service = UserService(db)
                
                if not self.check_user_state(user.telegram_id, UserStateEnum.AWAITING_NAME_EDIT.value):
                    return
                
                new_name = message.text.strip()
                
                # Validate name
                if len(new_name) < 2 or len(new_name) > 100:
                    texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                    self.send_message(
                        chat_id=message.chat.id,
                        text=texts.get_invalid_name_message(),
                        reply_markup=self._get_cancel_keyboard(user.language)
                    )
                    return
                
                # Update name
                user_service.update_user_info(user.telegram_id, full_name=new_name)
                self.clear_user_state(user.telegram_id)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.send_message(
                    chat_id=message.chat.id,
                    text=texts.get_name_updated_message(new_name),
                    reply_markup=self.profile_keyboard.get_edit_profile_keyboard(user.language)
                )
                
                self.log_user_action(user.telegram_id, "NAME_UPDATED")

        except Exception as e:
            self.handle_error(e, message.from_user.id, "name_input")

    def handle_phone_input(self, message: types.Message):
        """Handle phone input from user"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                user_service = UserService(db)
                
                if not self.check_user_state(user.telegram_id, UserStateEnum.AWAITING_PHONE_EDIT.value):
                    return
                
                # Handle contact or text phone number
                if message.contact:
                    phone_number = message.contact.phone_number
                elif message.text:
                    phone_number = message.text.strip()
                else:
                    return
                
                # Validate phone number
                if not PhoneValidator.validate_phone(phone_number):
                    texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                    self.send_message(
                        chat_id=message.chat.id,
                        text=texts.get_invalid_phone_message(),
                        reply_markup=self._get_phone_share_keyboard(user.language)
                    )
                    return
                
                # Format phone number
                formatted_phone = PhoneValidator.format_phone(phone_number)
                
                # Update phone
                user_service.update_user_info(user.telegram_id, phone_number=formatted_phone)
                self.clear_user_state(user.telegram_id)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.send_message(
                    chat_id=message.chat.id,
                    text=texts.get_phone_updated_message(formatted_phone),
                    reply_markup=self.profile_keyboard.get_edit_profile_keyboard(user.language)
                )
                
                self.log_user_action(user.telegram_id, "PHONE_UPDATED")

        except Exception as e:
            self.handle_error(e, message.from_user.id, "phone_input")

    def _show_profile(self, chat_id: int, message_id: int, user):
        """Show user profile information"""
        try:
            texts = self.texts_uz if user.language == 'uz' else self.texts_ru
            
            profile_text = texts.get_user_profile_message(
                name=user.full_name or "Kiritilmagan",
                phone=user.phone_number or "Kiritilmagan",
                location=f"{user.region or 'Noma\'lum'}, {user.district or 'Noma\'lum'}",
                gender=user.gender.value if user.gender else "Kiritilmagan",
                registration_date=format_datetime(user.created_at, 'date')
            )
            
            if message_id:
                self.edit_message(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=profile_text,
                    reply_markup=self.profile_keyboard.get_profile_keyboard(user.language)
                )
            else:
                self.send_message(
                    chat_id=chat_id,
                    text=profile_text,
                    reply_markup=self.profile_keyboard.get_profile_keyboard(user.language)
                )

        except Exception as e:
            self.handle_error(e, None, "_show_profile")

    def _get_cancel_keyboard(self, language: str):
        """Get cancel keyboard for state operations"""
        keyboard = types.InlineKeyboardMarkup()
        
        cancel_text = "❌ Bekor qilish" if language == 'uz' else "❌ Отменить"
        cancel_btn = types.InlineKeyboardButton(
            cancel_text,
            callback_data="edit_profile"
        )
        keyboard.add(cancel_btn)
        
        return keyboard

    def _get_phone_share_keyboard(self, language: str):
        """Get phone sharing keyboard"""
        keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        
        if language == 'uz':
            share_btn = types.KeyboardButton("📞 Telefon raqamini ulashish", request_contact=True)
            manual_btn = types.KeyboardButton("✍️ Qo'lda kiritish")
        else:
            share_btn = types.KeyboardButton("📞 Поделиться номером", request_contact=True)
            manual_btn = types.KeyboardButton("✍️ Ввести вручную")
        
        keyboard.add(share_btn)
        keyboard.add(manual_btn)
        
        return keyboard

    def _get_back_to_settings_keyboard(self, language: str):
        """Get back to settings keyboard"""
        keyboard = types.InlineKeyboardMarkup()
        
        back_text = "🔙 Sozlamalarga" if language == 'uz' else "🔙 К настройкам"
        back_btn = types.InlineKeyboardButton(
            back_text,
            callback_data="profile_settings"
        )
        keyboard.add(back_btn)
        
        return keyboard


@bot.message_handler(commands=['profile'])
def handle_profile_command(message):
    handler = ProfileHandler()
    handler.handle_user_profile(message)

# Profile button from main keyboard
@bot.message_handler(func=lambda msg: msg.text and "👤" in msg.text and 
                    ("Profilim" in msg.text or "Профиль" in msg.text))
def handle_profile_button(message):
    handler = ProfileHandler()
    handler.handle_user_profile(message)

# Edit profile callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('edit_profile_'))
def handle_edit_profile_wrapper(call):
    handler = ProfileHandler()
    handler.handle_edit_profile(call)

# Edit name
@bot.callback_query_handler(func=lambda call: call.data == "edit_name")
def handle_edit_name_wrapper(call):
    handler = ProfileHandler()
    handler.handle_edit_name(call)

# Edit phone
@bot.callback_query_handler(func=lambda call: call.data == "edit_phone")
def handle_edit_phone_wrapper(call):
    handler = ProfileHandler()
    handler.handle_edit_phone(call)

# Edit location
@bot.callback_query_handler(func=lambda call: call.data == "edit_location")
def handle_edit_location_wrapper(call):
    handler = ProfileHandler()
    handler.handle_edit_location(call)

# Edit age
@bot.callback_query_handler(func=lambda call: call.data == "edit_age")
def handle_edit_age_wrapper(call):
    handler = ProfileHandler()
    handler.handle_edit_age(call)

# Edit gender
@bot.callback_query_handler(func=lambda call: call.data == "edit_gender")  
def handle_edit_gender_wrapper(call):
    handler = ProfileHandler()
    handler.handle_edit_gender(call)