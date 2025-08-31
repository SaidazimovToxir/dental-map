from telebot import types
from app.config.database import get_db_session
from app.presentation.handlers.base_handler import BaseHandler
from app.presentation.keyboards.user.main_keyboard import UserMainKeyboard
from app.presentation.keyboards.user.language_keyboard import LanguageKeyboard
from app.presentation.texts.uzbek.user_texts import UserTextsUz
from app.presentation.texts.russian.user_texts import UserTextsRu
from app.core.utils.enums import UserStateEnum
from app.core.utils.constants import Commands
from app.config.bot_config import bot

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
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                
                self.log_user_action(user.telegram_id, "START_COMMAND")
                
                # Debug logging
                print(f"🔍 DEBUG: User data - Language: {user.language}, Name: {user.first_name}, Phone: {user.phone_number}, Location: {user.latitude}, {user.longitude}")
                
                # Update last activity
                user_service = self.get_user_service(db)
                user_service.update_last_activity(user.telegram_id)
                
                # Check if user needs to select language
                if not user.language:
                    print("🔍 DEBUG: User has no language, showing language selection")
                    self.clear_user_state(user.telegram_id)
                    self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_LANGUAGE.value)
                    
                    welcome_text = (
                        "🦷 <b>Dental Map Bot</b>ga xush kelibsiz!\n\n"
                        "🌍 Iltimos, tilni tanlang / Пожалуйста, выберите язык:"
                    )
                    
                    self.send_message(
                        chat_id=message.chat.id,
                        text=welcome_text,
                        reply_markup=self.language_keyboard.get_language_selection_keyboard()
                    )
                    return

                # Get user's language texts
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Check if user needs to provide name
                if not user.first_name or user.first_name == "Unknown":
                    print("🔍 DEBUG: User has no name, requesting name input")
                    self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_NAME.value)
                    
                    name_text = texts.get_name_request_message()
                    self.send_message(
                        chat_id=message.chat.id,
                        text=name_text
                    )
                    return
                
                # Check if user needs to provide phone number
                if not user.phone_number:
                    print("🔍 DEBUG: User has no phone, requesting phone input")
                    self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_PHONE.value)
                    
                    self.send_message(
                        chat_id=message.chat.id,
                        text=texts.get_phone_request_message(),
                        reply_markup=self._get_phone_keyboard(user.language)
                    )
                    return
                
                # Check if user needs to provide location
                if not user.latitude or not user.longitude:
                    print("🔍 DEBUG: User has no location, requesting location input")
                    self._check_user_location(message.chat.id, None, user, texts)
                    return
                
                # User has all required info, send welcome message with main menu
                print("🔍 DEBUG: User has all required info, showing main menu")
                welcome_text = texts.get_welcome_message(user.first_name)
                
                self.send_message(
                    chat_id=message.chat.id,
                    text=welcome_text,
                    reply_markup=self.main_keyboard.get_main_keyboard(user.language)
                )

        except Exception as e:
            self.handle_error(e, message.from_user.id, "start_command")

    def handle_help_command(self, message: types.Message):
        """Handle /help command"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                
                self.log_user_action(user.telegram_id, "HELP_COMMAND")
                
                # Get user's language texts
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                help_text = texts.get_help_message()
                
                self.send_message(
                    chat_id=message.chat.id,
                    text=help_text,
                    reply_markup=self.main_keyboard.get_main_keyboard(user.language)
                )

        except Exception as e:
            self.handle_error(e, message.from_user.id, "help_command")

    def handle_language_selection(self, call: types.CallbackQuery):
        """Handle language selection"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse language from callback data
                language = call.data.split('lang_')[1]  # lang_uz or lang_ru
                
                # Update user language
                user_service = self.get_user_service(db)
                user_service.update_language(user.telegram_id, language)
                
                self.log_user_action(user.telegram_id, f"LANGUAGE_SELECTED_{language.upper()}")
                
                # Get texts for selected language
                texts = self.texts_uz if language == 'uz' else self.texts_ru
                
                # Check if user needs to provide name
                if not user.first_name or user.first_name == "Unknown":
                    self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_NAME.value)
                    
                    name_text = texts.get_name_request_message()
                    self.send_message(
                        chat_id=call.message.chat.id,
                        text=name_text
                    )
                else:
                    # User has name, check phone
                    self._check_user_phone(call.message.chat.id, None, user, texts)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "language_selection")

    def handle_name_input(self, message: types.Message):
        """Handle name input from user"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                
                state = self.get_user_state(user.telegram_id)
                if state != UserStateEnum.AWAITING_NAME.value:
                    return
                
                name = message.text.strip() if message.text else ""
                
                if not name or len(name) < 2:
                    texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                    self.send_message(
                        chat_id=message.chat.id,
                        text=texts.get_invalid_name_message()
                    )
                    return
                
                # Update user name
                user_service = self.get_user_service(db)
                user_service.update_profile(user.telegram_id, {"first_name": name})
                
                self.log_user_action(user.telegram_id, "NAME_PROVIDED")
                
                # Get texts for user language
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Proceed to phone step
                self._request_phone(message.chat.id, user, texts)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "name_input")

    def handle_phone_contact(self, message: types.Message):
        """Handle phone number sharing"""
        print(f"🔍 DEBUG: handle_phone_contact called for message: {message}")
        print(f"🔍 DEBUG: Message contact: {message.contact}")
        print(f"🔍 DEBUG: Message text: {message.text}")
        
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                
                print(f"🔍 DEBUG: Phone contact received for user {user.telegram_id}")
                print(f"🔍 DEBUG: User data - Language: {user.language}, Name: {user.first_name}, Phone: {user.phone_number}")
                
                # Get phone number from contact
                phone_number = None
                if message.contact:
                    phone_number = message.contact.phone_number
                    print(f"🔍 DEBUG: Got phone from contact: {phone_number}")
                elif message.text and message.text.startswith(('+', '9')):
                    phone_number = message.text
                    print(f"🔍 DEBUG: Got phone from text: {phone_number}")
                
                if not phone_number:
                    print("🔍 DEBUG: No valid phone number found")
                    texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                    self.send_message(
                        chat_id=message.chat.id,
                        text=texts.get_invalid_phone_message(),
                        reply_markup=self._get_phone_keyboard(user.language)
                    )
                    return
                
                print(f"🔍 DEBUG: Updating phone number: {phone_number}")
                
                # Update user phone number
                user_service = self.get_user_service(db)
                updated_user = user_service.update_phone_number(user.telegram_id, phone_number)
                print(f"🔍 DEBUG: Phone update result: {updated_user}")
                
                self.log_user_action(user.telegram_id, "PHONE_NUMBER_PROVIDED")
                
                # Get updated user data
                user = user_service.get_by_telegram_id(user.telegram_id)
                print(f"🔍 DEBUG: Updated user data - Phone: {user.phone_number}")
                
                # Get texts for user language
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                print("🔍 DEBUG: Proceeding to location check")
                # Check location
                try:
                    self._check_user_location(message.chat.id, None, user, texts)
                    print("🔍 DEBUG: Location check completed successfully")
                except Exception as e:
                    print(f"🔍 DEBUG: Error in location check: {e}")
                    import traceback
                    traceback.print_exc()

        except Exception as e:
            print(f"🔍 DEBUG: Error in handle_phone_contact: {e}")
            print(f"🔍 DEBUG: Error type: {type(e)}")
            import traceback
            traceback.print_exc()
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

    def _check_user_phone(self, chat_id: int, message_id: int, user, texts):
        """Check if user needs to provide phone number"""
        if not user.phone_number:
            self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_PHONE.value)
            
            phone_text = texts.get_phone_request_message()
            reply_markup = self._get_phone_keyboard(user.language)
            
            # Always send new message for reply keyboard
            self.send_message(chat_id, phone_text, reply_markup)
        else:
            # User has phone, check location
            self._check_user_location(chat_id, message_id, user, texts)

    def _request_phone(self, chat_id: int, user, texts):
        """Request phone number from user"""
        self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_PHONE.value)
        
        phone_text = texts.get_phone_request_message()
        reply_markup = self._get_phone_keyboard(user.language)
        
        self.send_message(chat_id, phone_text, reply_markup)

    def _check_user_location(self, chat_id: int, message_id: int, user, texts):
        """Check if user needs to provide location"""
        print(f"🔍 DEBUG: Checking user location - Latitude: {user.latitude}, Longitude: {user.longitude}")
        
        if not user.latitude or not user.longitude:
            print("🔍 DEBUG: User has no location, requesting location input")
            self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_LOCATION.value)
            
            location_text = texts.get_location_request_message()
            reply_markup = self._get_location_keyboard(user.language)
            
            # Debug log
            self.log_user_action(user.telegram_id, f"REQUESTING_LOCATION: {location_text[:50]}...")
            
            print(f"🔍 DEBUG: Sending location request with text: {location_text[:100]}...")
            print(f"🔍 DEBUG: Reply markup: {reply_markup}")
            
            try:
                # Always send new message for reply keyboard
                self.send_message(chat_id, location_text, reply_markup)
                print("🔍 DEBUG: Location request sent successfully")
            except Exception as e:
                print(f"🔍 DEBUG: Error sending location request: {e}")
                import traceback
                traceback.print_exc()
        else:
            # User has all required info
            print("🔍 DEBUG: User has location, completing registration")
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

@bot.message_handler(commands=['start'])
def handle_start_command_wrapper(message):
    handler = StartHandler()
    handler.handle_start_command(message)

@bot.message_handler(commands=['help'])
def handle_help_command_wrapper(message):
    handler = StartHandler()
    handler.handle_help_command(message)

@bot.callback_query_handler(func=lambda call: call.data.startswith('lang_'))
def handle_language_selection_wrapper(call):
    handler = StartHandler()
    handler.handle_language_selection(call)

@bot.message_handler(content_types=['contact'])
def handle_contact_wrapper(message):
    # User state aniqlanadi
    state = StartHandler().get_user_state(message.from_user.id)

    if state == UserStateEnum.AWAITING_PHONE.value:
        # Oddiy user uchun
        handler = StartHandler()
        handler.handle_phone_contact(message)
    elif state == UserStateEnum.DENTIST_AWAITING_PHONE.value:
        # Dentist uchun
        from app.presentation.handlers.dentist.registration_handler import DentistRegistrationHandler
        dentist_handler = DentistRegistrationHandler()
        dentist_handler.handle_dentist_phone_input(message)
    else:
        print(f"🔍 DEBUG: Contact kelib tushdi, lekin state {state}, handler topilmadi")


@bot.message_handler(content_types=['location'])
def handle_location_wrapper(message):
    # User state aniqlanadi
    state = StartHandler().get_user_state(message.from_user.id)

    if state == UserStateEnum.AWAITING_LOCATION.value:
        # Bu oddiy user uchun
        handler = StartHandler()
        handler.handle_location_sharing(message)
    elif state == UserStateEnum.DENTIST_AWAITING_LOCATION.value:
        # Bu dentist uchun
        from app.presentation.handlers.dentist.registration_handler import DentistRegistrationHandler
        dentist_handler = DentistRegistrationHandler()
        dentist_handler.handle_gps_location_input(message)
    else:
        print(f"🔍 DEBUG: Location kelib tushdi, lekin state {state}, handler topilmadi")

# Text message handler for state-based processing
@bot.message_handler(func=lambda message: message.content_type == 'text' and 
                    StartHandler().get_user_state(message.from_user.id) == UserStateEnum.AWAITING_NAME.value)
def handle_name_input_wrapper(message):
    handler = StartHandler()
    handler.handle_name_input(message)

@bot.message_handler(func=lambda message: message.content_type == 'text' and 
                    StartHandler().get_user_state(message.from_user.id) == UserStateEnum.AWAITING_PHONE.value and 
                    not message.contact)
def handle_phone_text_wrapper(message):
    handler = StartHandler()
    handler.handle_phone_contact(message)