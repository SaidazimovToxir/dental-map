from telebot import types
from app.config.database import get_db_session
from app.presentation.handlers.base_handler import BaseHandler
from app.presentation.keyboards.user.location_keyboard import LocationKeyboard
from app.presentation.texts.uzbek.user_texts import UserTextsUz
from app.presentation.texts.russian.user_texts import UserTextsRu
from app.core.services.user_service import UserService
from app.core.services.location_service import LocationService
from app.core.utils.enums import UserStateEnum
from app.core.utils.constants import Emojis
from app.core.utils.validators import PhoneValidator
from app.config.bot_config import bot


class RegistrationHandler(BaseHandler):
    def __init__(self):
        super().__init__()
        self.location_keyboard = LocationKeyboard()
        self.texts_uz = UserTextsUz()
        self.texts_ru = UserTextsRu()

    def handle_region_selection(self, call: types.CallbackQuery):
        """Handle region selection from callback"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse region code
                region_code = call.data.split('_')[1]  # region_toshkent_sh
                
                # Save region to user data
                self.update_user_data(user.telegram_id, 'selected_region_code', region_code)
                
                location_service = LocationService(db)
                
                # Get districts for selected region
                districts = location_service.get_districts_by_region(region_code, user.language)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                if not districts:
                    self.answer_callback_query(call.id, "Tumanlar topilmadi", show_alert=True)
                    return
                
                # Show district selection
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_district_selection_message(),
                    reply_markup=self.location_keyboard.get_districts_keyboard(districts, user.language)
                )
                
                self.log_user_action(user.telegram_id, f"REGION_SELECTED_{region_code}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "region_selection")

    def handle_district_selection(self, call: types.CallbackQuery):
        """Handle district selection"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse district code
                district_code = call.data.split('_')[1]  # district_bektemir
                
                user_data = self.get_user_data(user.telegram_id)
                region_code = user_data.get('selected_region_code')
                
                if not region_code:
                    self.answer_callback_query(call.id, "Viloyat tanlanmagan", show_alert=True)
                    return
                
                location_service = LocationService(db)
                
                # Get region and district names
                regions = location_service.get_regions(user.language)
                region_name = None
                for region in regions:
                    if region['code'] == region_code:
                        region_name = region['name']
                        break
                
                districts = location_service.get_districts_by_region(region_code, user.language)
                district_name = None
                for district in districts:
                    if district['code'] == district_code:
                        district_name = district['name']
                        break
                
                if not region_name or not district_name:
                    self.answer_callback_query(call.id, "Lokatsiya ma'lumotlari topilmadi", show_alert=True)
                    return
                
                # Update user location
                user_service = UserService(db)
                user_service.update_location_by_region_district(
                    telegram_id=user.telegram_id,
                    region=region_name,
                    district=district_name
                )
                
                # Clear user data
                self.clear_user_data(user.telegram_id)
                
                # Complete registration
                self._complete_registration(call.message.chat.id, user, region_name, district_name)
                
                self.log_user_action(user.telegram_id, f"DISTRICT_SELECTED_{district_code}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "district_selection")

    def handle_location_received(self, message: types.Message):
        """Handle GPS location received"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                
                if not message.location:
                    texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                    self.send_message(
                        chat_id=message.chat.id,
                        text="Lokatsiya ma'lumoti topilmadi. Qayta urinib ko'ring."
                    )
                    return
                
                latitude = message.location.latitude
                longitude = message.location.longitude
                
                # Validate coordinates
                location_service = LocationService(db)
                if not location_service.validate_coordinates(latitude, longitude):
                    texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                    self.send_message(
                        chat_id=message.chat.id,
                        text="Noto'g'ri lokatsiya koordinatalari. O'zbekiston hududida bo'lishi kerak."
                    )
                    return
                
                # Update user location
                user_service = UserService(db)
                user_service.update_location(
                    telegram_id=user.telegram_id,
                    latitude=latitude,
                    longitude=longitude
                )
                
                # Try to get location name (simple implementation)
                region = "Toshkent shahri"  # Default, in real app use geocoding
                district = "Markaz"
                
                # Complete registration
                self._complete_registration(message.chat.id, user, region, district)
                
                self.log_user_action(user.telegram_id, f"GPS_LOCATION_PROVIDED")

        except Exception as e:
            self.handle_error(e, message.from_user.id, "location_received")

    def handle_phone_number_input(self, message: types.Message):
        """Handle manual phone number input"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                
                state = self.get_user_state(user.telegram_id)
                if state != UserStateEnum.AWAITING_PHONE.value:
                    return
                
                phone_number = message.text.strip() if message.text else ""
                
                # Validate phone number
                if not PhoneValidator.validate_uzbek_phone(phone_number):
                    texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                    self.send_message(
                        chat_id=message.chat.id,
                        text=texts.get_invalid_phone_message(),
                        reply_markup=self._get_phone_keyboard(user.language)
                    )
                    return
                
                # Format phone number
                formatted_phone = PhoneValidator.format_uzbek_phone(phone_number)
                
                # Update user phone
                user_service = UserService(db)
                user_service.update_phone_number(user.telegram_id, formatted_phone)
                
                self.log_user_action(user.telegram_id, "PHONE_NUMBER_PROVIDED_MANUAL")
                
                # Proceed to location step
                self._request_location(message.chat.id, user)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "phone_number_input")

    def handle_phone_contact_shared(self, message: types.Message):
        """Handle phone contact shared"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                
                if not message.contact:
                    return
                
                phone_number = message.contact.phone_number
                
                # Validate phone number
                if not PhoneValidator.validate_uzbek_phone(phone_number):
                    texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                    self.send_message(
                        chat_id=message.chat.id,
                        text=texts.get_invalid_phone_message()
                    )
                    return
                
                # Format phone number
                formatted_phone = PhoneValidator.format_uzbek_phone(phone_number)
                
                # Update user phone
                user_service = UserService(db)
                user_service.update_phone_number(user.telegram_id, formatted_phone)
                
                self.log_user_action(user.telegram_id, "PHONE_CONTACT_SHARED")
                
                # Proceed to location step
                self._request_location(message.chat.id, user)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "phone_contact_shared")

    def handle_skip_optional_info(self, call: types.CallbackQuery):
        """Handle skipping optional information"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Complete registration with minimal info
                self._complete_registration(call.message.chat.id, user)
                
                self.log_user_action(user.telegram_id, "OPTIONAL_INFO_SKIPPED")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "skip_optional_info")

    def _request_location(self, chat_id: int, user):
        """Request location from user"""
        try:
            self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_LOCATION.value)
            
            texts = self.texts_uz if user.language == 'uz' else self.texts_ru
            
            self.send_message(
                chat_id=chat_id,
                text=texts.get_location_request_message(),
                reply_markup=self.location_keyboard.get_location_methods_keyboard(user.language)
            )
            
        except Exception as e:
            self.handle_error(e, user.telegram_id, "_request_location")

    def _complete_registration(self, chat_id: int, user, region: str = None, district: str = None):
        """Complete user registration"""
        try:
            with get_db_session() as db:
                user_service = UserService(db)
                
                # Mark registration as complete
                user_service.complete_registration(user.telegram_id)
                
                # Clear states and data
                self.clear_user_state(user.telegram_id)
                self.clear_user_data(user.telegram_id)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Send completion message
                completion_text = texts.get_registration_complete_message()
                
                from app.presentation.keyboards.user.main_keyboard import UserMainKeyboard
                main_keyboard = UserMainKeyboard()
                
                self.send_message(
                    chat_id=chat_id,
                    text=completion_text,
                    reply_markup=main_keyboard.get_main_keyboard(user.language)
                )
                
                self.log_user_action(user.telegram_id, "REGISTRATION_COMPLETED")
                
                # Notify monitoring group
                from app.config.bot_config import notify_new_user
                notify_new_user(user.telegram_id, user.username, user.phone_number)

        except Exception as e:
            self.handle_error(e, user.telegram_id, "_complete_registration")

    def _get_phone_keyboard(self, language: str):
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

    def handle_registration_restart(self, call: types.CallbackQuery):
        """Handle registration restart"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Clear all user data and state
                self.clear_user_data(user.telegram_id)
                self.clear_user_state(user.telegram_id)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Start registration process again from language selection
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text="🔄 Ro'yxatdan o'tish qaytadan boshlanmoqda...",
                    reply_markup=None
                )
                
                # Send language selection keyboard
                from app.presentation.keyboards.user.language_keyboard import LanguageKeyboard
                lang_keyboard = LanguageKeyboard()
                
                self.send_message(
                    chat_id=call.message.chat.id,
                    text=texts.get_name_request_message(),
                    reply_markup=None
                )
                
                self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_NAME.value)
                
                self.log_user_action(user.telegram_id, "REGISTRATION_RESTARTED")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "registration_restart")

    def handle_cancel_registration(self, message: types.Message):
        """Handle registration cancellation"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                
                # Clear registration data
                self.clear_user_data(user.telegram_id)
                self.clear_user_state(user.telegram_id)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.send_message(
                    chat_id=message.chat.id,
                    text=texts.get_cancelled_message(),
                    reply_markup=types.ReplyKeyboardRemove()
                )
                
                # Send start again option
                from app.presentation.keyboards.user.language_keyboard import LanguageKeyboard
                lang_keyboard = LanguageKeyboard()
                
                self.send_message(
                    chat_id=message.chat.id,
                    text="Qaytadan boshlash uchun /start buyrug'ini yuboring.",
                    reply_markup=lang_keyboard.get_restart_keyboard(user.language)
                )
                
                self.log_user_action(user.telegram_id, "REGISTRATION_CANCELLED")

        except Exception as e:
            self.handle_error(e, message.from_user.id, "cancel_registration")

    def handle_manual_location_selection(self, call: types.CallbackQuery):
        """Handle manual location selection"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Set state for region selection
                self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_REGION.value)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_region_selection_message(),
                    reply_markup=self.location_keyboard.get_regions_keyboard(user.language)
                )
                
                self.log_user_action(user.telegram_id, "MANUAL_LOCATION_SELECTED")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "manual_location_selection")

    def handle_back_to_regions(self, call: types.CallbackQuery):
        """Handle back to regions button"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Set state for region selection
                self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_REGION.value)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_region_selection_message(),
                    reply_markup=self.location_keyboard.get_regions_keyboard(user.language)
                )
                
                self.log_user_action(user.telegram_id, "BACK_TO_REGIONS")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "back_to_regions")


# Region selection
@bot.callback_query_handler(func=lambda call: call.data.startswith('region_'))
def handle_region_selection_wrapper(call):
    handler = RegistrationHandler()
    handler.handle_region_selection(call)

# District selection  
@bot.callback_query_handler(func=lambda call: call.data.startswith('district_'))
def handle_district_selection_wrapper(call):
    handler = RegistrationHandler()
    handler.handle_district_selection(call)

# Manual location selection
@bot.callback_query_handler(func=lambda call: call.data == "manual_location_selection")
def handle_manual_location_selection_wrapper(call):
    handler = RegistrationHandler()
    handler.handle_manual_location_selection(call)

# Back to regions
@bot.callback_query_handler(func=lambda call: call.data == "back_to_regions")
def handle_back_to_regions_wrapper(call):
    handler = RegistrationHandler()
    handler.handle_back_to_regions(call)

# Restart registration
@bot.callback_query_handler(func=lambda call: call.data == "restart_registration")
def handle_restart_registration_wrapper(call):
    handler = RegistrationHandler()
    handler.handle_registration_restart(call)

# Phone input (state-based)
@bot.message_handler(func=lambda msg: msg.content_type == 'text' and 
                    RegistrationHandler().check_user_state(msg.from_user.id, UserStateEnum.AWAITING_PHONE.value))
def handle_registration_phone_wrapper(message):
    handler = RegistrationHandler()
    handler.handle_phone_number_input(message)

# Location text input (state-based)
@bot.message_handler(func=lambda msg: msg.content_type == 'text' and 
                    RegistrationHandler().check_user_state(msg.from_user.id, UserStateEnum.AWAITING_LOCATION.value))
def handle_registration_location_wrapper(message):
    handler = RegistrationHandler()
    handler.handle_location_received(message)