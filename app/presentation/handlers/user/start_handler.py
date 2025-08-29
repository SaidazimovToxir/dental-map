from telebot import types
from app.config.database import get_db_session
from app.presentation.handlers.base_handler import BaseHandler
from app.presentation.keyboards.user.main_keyboard import UserMainKeyboard
from app.presentation.keyboards.user.language_keyboard import LanguageKeyboard
from app.presentation.texts.uzbek.user_texts import UserTextsUz
from app.presentation.texts.russian.user_texts import UserTextsRu
from app.core.utils.enums import UserStateEnum
from app.core.utils.constants import Commands

class StartHandler(BaseHandler):
    def __init__(self):
        super().__init__()
        self.main_keyboard = UserMainKeyboard()
        self.language_keyboard = LanguageKeyboard()
        self.texts_uz = UserTextsUz()
        self.texts_ru = UserTextsRu()

    def handle_start_command(self, message: types.Message):
        """Handle /start command"""
        try:
            # Debug: oddiy xabar yuborish
            self.send_message(
                chat_id=message.chat.id,
                text="🦷 Dental Map Bot'ga xush kelibsiz! /start buyrug'i ishlayapti."
            )
            
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                
                self.log_user_action(user.telegram_id, "START_COMMAND")
                
                # Update last activity
                user_service = self.get_user_service(db)
                user_service.update_last_activity(user.telegram_id)
                
                # Check if user needs to select language
                if not user.language:
                    self.clear_user_state(user.telegram_id)
                    self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_LOCATION.value)
                    
                    welcome_text = (
                        "🦷 <b>Dental Map Bot</b>ga xush kelibsiz!\n\n"
                        "🌍 Tilni tanlang / Выберите язык:"
                    )
                    
                    self.send_message(
                        chat_id=message.chat.id,
                        text=welcome_text,
                        reply_markup=self.language_keyboard.get_language_selection_keyboard()
                    )
                    return

                # Get user's language texts
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Send welcome message with main menu
                welcome_text = texts.get_welcome_message(user.first_name)
                
                self.send_message(
                    chat_id=message.chat.id,
                    text=welcome_text,
                    reply_markup=self.main_keyboard.get_main_keyboard(user.language)
                )

        except Exception as e:
            self.handle_error(e, message.from_user.id, "start_command")

    def handle_language_selection(self, call: types.CallbackQuery):
        """Handle language selection"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse language from callback data
                language = call.data.split('_')[1]  # lang_uz or lang_ru
                
                # Update user language
                user_service = self.get_user_service(db)
                user_service.update_language(user.telegram_id, language)
                
                self.log_user_action(user.telegram_id, f"LANGUAGE_SELECTED_{language.upper()}")
                
                # Get texts for selected language
                texts = self.texts_uz if language == 'uz' else self.texts_ru
                
                # Check if user needs to provide phone number
                if not user.phone_number:
                    self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_PHONE.value)
                    
                    self.edit_message(
                        chat_id=call.message.chat.id,
                        message_id=call.message.message_id,
                        text=texts.get_phone_request_message(),
                        reply_markup=self._get_phone_keyboard(language)
                    )
                else:
                    # User has phone, check location
                    self._check_user_location(call.message.chat.id, call.message.message_id, user, texts)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "language_selection")

    def handle_phone_contact(self, message: types.Message):
        """Handle phone number sharing"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                
                # Get phone number from contact
                phone_number = None
                if message.contact:
                    phone_number = message.contact.phone_number
                elif message.text and message.text.startswith(('+', '9')):
                    phone_number = message.text
                
                if not phone_number:
                    texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                    self.send_message(
                        chat_id=message.chat.id,
                        text=texts.get_invalid_phone_message(),
                        reply_markup=self._get_phone_keyboard(user.language)
                    )
                    return
                
                # Update user phone number
                user_service = self.get_user_service(db)
                user_service.update_phone_number(user.telegram_id, phone_number)
                
                self.log_user_action(user.telegram_id, "PHONE_NUMBER_PROVIDED")
                
                # Get texts for user language
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Check location
                self._check_user_location(message.chat.id, None, user, texts)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "phone_contact")

    def handle_location_sharing(self, message: types.Message):
        """Handle location sharing"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                
                latitude = None
                longitude = None
                
                if message.location:
                    latitude = message.location.latitude
                    longitude = message.location.longitude
                
                if latitude and longitude:
                    # Update user location
                    user_service = self.get_user_service(db)
                    user_service.update_location(
                        telegram_id=user.telegram_id,
                        latitude=latitude,
                        longitude=longitude
                    )
                    
                    self.log_user_action(user.telegram_id, "LOCATION_PROVIDED_GPS")
                else:
                    # Handle manual location selection
                    self._handle_manual_location(message, user)
                    return
                
                # Complete registration
                self._complete_registration(message.chat.id, user)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "location_sharing")

    def _check_user_location(self, chat_id: int, message_id: int, user, texts):
        """Check if user needs to provide location"""
        if not user.latitude or not user.longitude:
            self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_LOCATION.value)
            
            location_text = texts.get_location_request_message()
            reply_markup = self._get_location_keyboard(user.language)
            
            if message_id:
                self.edit_message(chat_id, message_id, location_text, reply_markup)
            else:
                self.send_message(chat_id, location_text, reply_markup)
        else:
            # User has all required info
            self._complete_registration(chat_id, user)

    def _handle_manual_location(self, message: types.Message, user):
        """Handle manual location selection"""
        # Set state for region selection
        self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_REGION.value)
        
        texts = self.texts_uz if user.language == 'uz' else self.texts_ru
        
        from app.presentation.keyboards.user.location_keyboard import LocationKeyboard
        location_keyboard = LocationKeyboard()
        
        self.send_message(
            chat_id=message.chat.id,
            text=texts.get_region_selection_message(),
            reply_markup=location_keyboard.get_regions_keyboard(user.language)
        )

    def _complete_registration(self, chat_id: int, user):
        """Complete user registration"""
        self.clear_user_state(user.telegram_id)
        
        texts = self.texts_uz if user.language == 'uz' else self.texts_ru
        
        # Send completion message
        completion_text = texts.get_registration_complete_message()
        
        self.send_message(
            chat_id=chat_id,
            text=completion_text,
            reply_markup=self.main_keyboard.get_main_keyboard(user.language)
        )
        
        self.log_user_action(user.telegram_id, "REGISTRATION_COMPLETED")

    def _get_phone_keyboard(self, language: str):
        """Get phone sharing keyboard"""
        if language == 'uz':
            button_text = "📞 Telefon raqamini ulashish"
        else:
            button_text = "📞 Поделиться номером"
        
        keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        phone_button = types.KeyboardButton(text=button_text, request_contact=True)
        keyboard.add(phone_button)
        
        return keyboard

    def _get_location_keyboard(self, language: str):
        """Get location sharing keyboard"""
        keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True, row_width=1)
        
        if language == 'uz':
            gps_button = types.KeyboardButton("📍 GPS lokatsiya", request_location=True)
            manual_button = types.KeyboardButton("🗺 Qo'lda tanlash")
        else:
            gps_button = types.KeyboardButton("📍 GPS локация", request_location=True)
            manual_button = types.KeyboardButton("🗺 Выбрать вручную")
        
        keyboard.add(gps_button)
        keyboard.add(manual_button)
        
        return keyboard