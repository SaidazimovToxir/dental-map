from calendar import c
from telebot import types
from app.config.database import get_db_session
from app.presentation.handlers.base_handler import BaseHandler
from app.presentation.keyboards.user.location_keyboard import LocationKeyboard
from app.presentation.keyboards.user.language_keyboard import LanguageKeyboard
from app.presentation.texts.uzbek.user_texts import UserTextsUz
from app.presentation.texts.russian.user_texts import UserTextsRu
from app.core.services import DentistService, LocationService, NotificationService
from app.core.models.dentist import DentistTypeEnum, WorkingHoursEnum
from app.core.utils.enums import UserStateEnum
from app.core.utils.constants import Emojis
from app.core.utils.validators import PhoneValidator
import json
from app.config.bot_config import bot


class DentistRegistrationHandler(BaseHandler):
    def __init__(self):
        super().__init__()
        self.location_keyboard = LocationKeyboard()
        self.language_keyboard = LanguageKeyboard()
        self.texts_uz = UserTextsUz()
        self.texts_ru = UserTextsRu()

    def handle_start_dentist_registration(self, message: types.Message):
        """Handle dentist registration start"""
        try:
            with get_db_session() as db:
                # Check if user already registered as dentist
                dentist_service = DentistService(db)
                existing_dentist = dentist_service.get_by_telegram_id(message.from_user.id)
                
                if existing_dentist:
                    self._handle_existing_dentist(message.chat.id, existing_dentist)
                    return
                
                # Start registration process
                self.set_user_state(message.from_user.id, UserStateEnum.DENTIST_REGISTRATION.value)
                self.clear_user_data(message.from_user.id)
                
                # Store basic telegram info
                telegram_data = {
                    'telegram_id': message.from_user.id,
                    'username': message.from_user.username,
                    'first_name': message.from_user.first_name,
                    'last_name': message.from_user.last_name
                }
                self.update_user_data(message.from_user.id, 'telegram_data', telegram_data)
                
                # Request language selection
                self.send_message(
                    chat_id=message.chat.id,
                    text=self._get_dentist_welcome_message(),
                    reply_markup=self._get_dentist_language_keyboard()
                )
                
                self.log_user_action(message.from_user.id, "DENTIST_REGISTRATION_STARTED")

        except Exception as e:
            self.handle_error(e, message.from_user.id, "start_dentist_registration")

    def handle_dentist_language_selection(self, call: types.CallbackQuery):
        """Handle language selection for dentist"""
        try:
            language = call.data.split('_')[2]  # lang_uz or lang_ru
            
            self.update_user_data(call.from_user.id, 'language', language)
            
            texts = self.texts_uz if language == 'uz' else self.texts_ru
            
            # Request full name
            self.set_user_state(call.from_user.id, UserStateEnum.DENTIST_AWAITING_NAME.value)
            
            self.edit_message(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text="👨‍⚕️ To'liq ism va familiyangizni kiriting:\n\n(Masalan: Dr. Aliyev Jasur Anvarovich)",
                reply_markup=None
            )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "dentist_language_selection")

    def handle_dentist_name_input(self, message: types.Message):
        """Handle dentist name input"""
        try:
            if not self.check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_NAME.value):
                return
            
            name = message.text.strip()
            
            # Validate name
            if len(name) < 5 or len(name) > 100:
                user_data = self.get_user_data(message.from_user.id)
                language = user_data.get('language', 'uz')
                texts = self.texts_uz if language == 'uz' else self.texts_ru
                
                self.send_message(
                    chat_id=message.chat.id,
                    text="❌ Ism-familiya 5-100 ta belgi bo'lishi kerak",
                    reply_markup=None
                )
                return
            
            self.update_user_data(message.from_user.id, 'full_name', name)
            
            user_data = self.get_user_data(message.from_user.id)
            language = user_data.get('language', 'uz')
            texts = self.texts_uz if language == 'uz' else self.texts_ru
            
            self.set_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_PHONE.value)
            
            self.send_message(
                chat_id=message.chat.id,
                text="📞 Telefon raqamingizni kiriting:",
                reply_markup=self._get_phone_keyboard(language)
            )

        except Exception as e:
            self.handle_error(e, message.from_user.id, "dentist_name_input")

    def handle_dentist_phone_input(self, message: types.Message):
        try:
            if not self.check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_PHONE.value):
                return
            
            if message.contact:
                phone_number = message.contact.phone_number
            elif message.text:
                phone_number = message.text.strip()
            else:
                return
            
            if not PhoneValidator.validate_uzbek_phone(phone_number):
                self.send_message(
                    chat_id=message.chat.id,
                    text="❌ Noto'g'ri telefon raqami"
                )
                return
            
            formatted_phone = PhoneValidator.format_uzbek_phone(phone_number)
            self.update_user_data(message.from_user.id, 'phone_number', formatted_phone)
            
            self.set_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_SPECIALIZATION.value)
            
            self.send_message(
                chat_id=message.chat.id,
                text="🦷 Mutaxassisligingizni tanlang:",
                reply_markup=self._get_specialization_keyboard()
            )

        except Exception as e:
            self.handle_error(e, message.from_user.id, "dentist_phone_input")

    def handle_specialization_selection(self, call: types.CallbackQuery):
        try:
            spec = call.data.split('_')[1]
            self.update_user_data(call.from_user.id, 'specialization', spec)
            
            self.set_user_state(call.from_user.id, UserStateEnum.DENTIST_AWAITING_EXPERIENCE.value)
            
            self.edit_message(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text="📅 Tajribangizni yillar soni (masalan: 5):",
                reply_markup=None
            )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "specialization_selection")

    def handle_experience_input(self, message: types.Message):
        try:
            if not self.check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_EXPERIENCE.value):
                return
            
            try:
                experience = int(message.text.strip())
                if experience < 0 or experience > 50:
                    raise ValueError()
            except ValueError:
                self.send_message(
                    chat_id=message.chat.id,
                    text="❌ 0-50 oralig'ida raqam kiriting"
                )
                return
            
            self.update_user_data(message.from_user.id, 'experience_years', experience)
            
            self.set_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_CLINIC_NAME.value)
            
            self.send_message(
                chat_id=message.chat.id,
                text="🏥 Klinika nomini kiriting:",
                reply_markup=None
            )

        except Exception as e:
            self.handle_error(e, message.from_user.id, "experience_input")

    def handle_clinic_name_input(self, message: types.Message):
        try:
            if not self.check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_CLINIC_NAME.value):
                return
            
            clinic_name = message.text.strip()
            if len(clinic_name) < 2 or len(clinic_name) > 200:
                self.send_message(
                    chat_id=message.chat.id,
                    text="❌ Klinika nomi 2-200 ta belgi bo'lishi kerak"
                )
                return
            
            self.update_user_data(message.from_user.id, 'clinic_name', clinic_name)
            
            self.set_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_CLINIC_ADDRESS.value)
            
            self.send_message(
                chat_id=message.chat.id,
                text="📍 Klinika manzilini kiriting:",
                reply_markup=None
            )

        except Exception as e:
            self.handle_error(e, message.from_user.id, "clinic_name_input")

    def handle_clinic_address_input(self, message: types.Message):
        try:
            if not self.check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_CLINIC_ADDRESS.value):
                return
            
            address = message.text.strip()
            if len(address) < 5:
                self.send_message(
                    chat_id=message.chat.id,
                    text="❌ Manzil juda qisqa"
                )
                return
            
            self.update_user_data(message.from_user.id, 'clinic_address', address)
            
            user_data = self.get_user_data(message.from_user.id)
            language = user_data.get('language', 'uz')
            
            self.set_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_LOCATION.value)
            
            self.send_message(
                chat_id=message.chat.id,
                text="🗺 Lokatsiyangizni tanlang:",
                reply_markup=self.location_keyboard.get_location_methods_keyboard(language)
            )

        except Exception as e:
            self.handle_error(e, message.from_user.id, "clinic_address_input")

    def handle_location_selection(self, call: types.CallbackQuery):
        try:
            if call.data == "request_gps_location":
                user_data = self.get_user_data(call.from_user.id)
                language = user_data.get('language', 'uz')
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text="📍 GPS lokatsiyangizni yuboring:",
                    reply_markup=self.location_keyboard.get_gps_share_keyboard(language)
                )
                
            elif call.data == "manual_location_selection":
                user_data = self.get_user_data(call.from_user.id)
                language = user_data.get('language', 'uz')
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text="🗺 Viloyatingizni tanlang:",
                    reply_markup=self.location_keyboard.get_regions_keyboard(language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "location_selection")

    def handle_gps_location_input(self, message: types.Message):
        try:
            if not self.check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_LOCATION.value):
                return
            
            if message.location:
                latitude = message.location.latitude
                longitude = message.location.longitude
                
                self.update_user_data(message.from_user.id, 'latitude', latitude)
                self.update_user_data(message.from_user.id, 'longitude', longitude)
                
                with get_db_session() as db:
                    location_service = LocationService(db)
                    region_district = location_service.get_region_by_coordinates(latitude, longitude)
                    
                    if region_district:
                        self.update_user_data(message.from_user.id, 'region', region_district['region'])
                        self.update_user_data(message.from_user.id, 'district', region_district['district'])
                
                self._request_working_hours(message.chat.id, message.from_user.id)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "gps_location_input")

    def handle_region_selection(self, call: types.CallbackQuery):
        try:
            region_code = call.data.split('_')[1]
            self.update_user_data(call.from_user.id, 'region_code', region_code)
            
            with get_db_session() as db:
                location_service = LocationService(db)
                user_data = self.get_user_data(call.from_user.id)
                language = user_data.get('language', 'uz')
                
                districts = location_service.get_districts_by_region(region_code, language)
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text="🏘 Tumaningizni tanlang:",
                    reply_markup=self.location_keyboard.get_districts_keyboard(region_code, districts, language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "region_selection")

    def handle_district_selection(self, call: types.CallbackQuery):
        try:
            parts = call.data.split('_')
            region_code = parts[1]
            district_code = parts[2]
            
            with get_db_session() as db:
                location_service = LocationService(db)
                location_info = location_service.get_location_info(region_code, district_code)
                
                if location_info:
                    self.update_user_data(call.from_user.id, 'region', location_info['region'])
                    self.update_user_data(call.from_user.id, 'district', location_info['district'])
                    self.update_user_data(call.from_user.id, 'latitude', location_info.get('latitude', 0))
                    self.update_user_data(call.from_user.id, 'longitude', location_info.get('longitude', 0))
                
                self._request_working_hours(call.message.chat.id, call.from_user.id)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "district_selection")

    def handle_working_hours_selection(self, call: types.CallbackQuery):
        try:
            working_type = call.data.split('_')[1]  # working_hours_regular
            self.update_user_data(call.from_user.id, 'working_hours_type', working_type)
            
            if working_type == 'regular':
                self.set_user_state(call.from_user.id, UserStateEnum.DENTIST_AWAITING_SCHEDULE.value)
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text="⏰ Ish jadvalingizni kiriting (masalan: 09:00-18:00, Dam olish: 13:00-14:00):",
                    reply_markup=None
                )
            else:
                self.update_user_data(call.from_user.id, 'working_schedule', {"type": "24/7"})
                self._request_services(call.message.chat.id, call.from_user.id)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "working_hours_selection")

    def handle_schedule_input(self, message: types.Message):
        try:
            if not self.check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_SCHEDULE.value):
                return
            
            schedule = message.text.strip()
            working_schedule = {
                "type": "regular",
                "schedule": schedule
            }
            
            self.update_user_data(message.from_user.id, 'working_schedule', working_schedule)
            self._request_services(message.chat.id, message.from_user.id)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "schedule_input")

    def handle_services_input(self, message: types.Message):
        try:
            if not self.check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_SERVICES.value):
                return
            
            services_text = message.text.strip()
            services = [service.strip() for service in services_text.split('\n') if service.strip()]
            
            self.update_user_data(message.from_user.id, 'services', services)
            self._complete_registration(message.chat.id, message.from_user.id)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "services_input")

    def _request_working_hours(self, chat_id: int, user_id: int):
        self.set_user_state(user_id, UserStateEnum.DENTIST_AWAITING_WORKING_HOURS.value)
        
        self.send_message(
            chat_id=chat_id,
            text="⏰ Ish vaqtingiz turini tanlang:",
            reply_markup=self._get_working_hours_keyboard()
        )

    def _request_services(self, chat_id: int, user_id: int):
        self.set_user_state(user_id, UserStateEnum.DENTIST_AWAITING_SERVICES.value)
        
        self.send_message(
            chat_id=chat_id,
            text="🦷 Xizmatlaringizni kiriting (har bir xizmatni yangi qatordan):\n\nMasalan:\nTish davolash\nTish o'chirish\nTish oqlash",
            reply_markup=None
        )

    def _complete_registration(self, chat_id: int, user_id: int):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                user_data = self.get_user_data(user_id)
                
                # Create dentist
                dentist_data = {
                    'telegram_id': user_data['telegram_data']['telegram_id'],
                    'telegram_username': user_data['telegram_data'].get('username'),
                    'full_name': user_data['full_name'],
                    'phone_number': user_data['phone_number'],
                    'language': user_data['language'],
                    'specialization': DentistTypeEnum(user_data['specialization']),
                    'experience_years': user_data['experience_years'],
                    'clinic_name': user_data['clinic_name'],
                    'clinic_address': user_data['clinic_address'],
                    'latitude': user_data.get('latitude', 0),
                    'longitude': user_data.get('longitude', 0),
                    'region': user_data.get('region', ''),
                    'district': user_data.get('district', ''),
                    'working_hours_type': WorkingHoursEnum(user_data['working_hours_type']),
                    'working_schedule': user_data['working_schedule'],
                    'services': user_data['services']
                }
                
                
                print('--------------------------------------------')
                print(dentist_data)
                print('--------------------------------------------')
                dentist = dentist_service.create_dentist(dentist_data)
                
                self.clear_user_state(user_id)
                self.clear_user_data(user_id)
                
                self.send_message(
                    chat_id=chat_id,
                    text=f"✅ Ariza yuborildi! Admin tomonidan ko'rib chiqiladi.\n\nArizangiz ID: {dentist.id}",
                    reply_markup=None
                )
                
                # Notify admins
                notification_service = NotificationService(db)
                notification_service.notify_admins_new_dentist(dentist)
                
                self.log_user_action(user_id, "DENTIST_REGISTRATION_COMPLETED")

        except Exception as e:
            self.handle_error(e, user_id, "_complete_registration")

    def _handle_existing_dentist(self, chat_id: int, dentist):
        status_text = {
            'pending': "⏳ Arizangiz ko'rib chiqilmoqda",
            'approved': "✅ Siz tasdiqlangansiz",
            'rejected': "❌ Arizangiz rad etilgan"
        }
        
        self.send_message(
            chat_id=chat_id,
            text=f"Siz allaqachon ro'yxatdan o'tgansiz.\n\nHolat: {status_text.get(dentist.status.value, 'Noma\'lum')}",
            reply_markup=None
        )

    def _get_dentist_welcome_message(self):
        return """🦷 Dental Map stomatolog paneli

Tizimga stomatolog sifatida qo'shilish uchun ariza bering.

Ro'yxatdan o'tish jarayoni:
1. Til tanlash
2. Shaxsiy ma'lumotlar
3. Klinika haqida ma'lumot
4. Lokatsiya
5. Ish jadvali
6. Xizmatlar ro'yxati

Tilni tanlang:"""

    def _get_phone_keyboard(self, language: str):
        keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        
        if language == 'uz':
            share_btn = types.KeyboardButton("📞 Telefon raqamini ulashish", request_contact=True)
        else:
            share_btn = types.KeyboardButton("📞 Поделиться номером", request_contact=True)
        
        keyboard.add(share_btn)
        return keyboard

    def _get_specialization_keyboard(self):
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        buttons = [
            ("👨 Erkak stomatolog", "spec_male"),
            ("👩 Ayol stomatolog", "spec_female"), 
            ("🧒 Bolalar stomatologi", "spec_children"),
            ("🦷 Umumiy stomatolog", "spec_general")
        ]
        
        for text, callback in buttons:
            keyboard.add(types.InlineKeyboardButton(text, callback_data=callback))
        
        return keyboard

    def _get_working_hours_keyboard(self):
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        buttons = [
            ("⏰ Oddiy (8-10 soat)", "working_hours_regular"),
            ("🕐 24/7 doimo", "working_hours_24_7")
        ]
        
        for text, callback in buttons:
            keyboard.add(types.InlineKeyboardButton(text, callback_data=callback))
        
        return keyboard

    def _get_dentist_language_keyboard(self):
        """Get language selection keyboard for dentist registration"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        uz_btn = types.InlineKeyboardButton(
            "🇺🇿 O'zbekcha", 
            callback_data="reg_dentist_uz" 
        )
        
        ru_btn = types.InlineKeyboardButton(
            "🇷🇺 Русский", 
            callback_data="reg_dentist_ru" 
        )
        
        keyboard.add(uz_btn, ru_btn)
        return keyboard

dentist_handler = DentistRegistrationHandler()

# 1. Dentist registration start command
@bot.message_handler(commands=['dentist_register'])
def handle_dentist_register_command(message):
    # handler = DentistRegistrationHandler()
    dentist_handler.handle_start_dentist_registration(message)

# 2. Dentist language selection (dentist_lang_ pattern bilan)
@bot.callback_query_handler(func=lambda call: call.data.startswith('reg_dentist_'))
def handle_dentist_language_selection_wrapper(call):
    # handler = DentistRegistrationHandler()
    dentist_handler.handle_dentist_language_selection(call)

@bot.message_handler(func=lambda msg: msg.contact and 
                    DentistRegistrationHandler().check_user_state(msg.from_user.id, 
                    UserStateEnum.DENTIST_AWAITING_PHONE.value))
def handle_dentist_contact_wrapper(message):
    # handler = DentistRegistrationHandler()
    dentist_handler.handle_dentist_phone_input(message)

@bot.message_handler(func=lambda msg: msg.location and 
                    DentistRegistrationHandler().check_user_state(msg.from_user.id, 
                    UserStateEnum.DENTIST_AWAITING_LOCATION.value))
def handle_dentist_location_wrapper(message):
    # handler = DentistRegistrationHandler()
    dentist_handler.handle_gps_location_input(message)

# 3. Dentist specialization selection (spec_ callbacks)
@bot.callback_query_handler(func=lambda call: call.data.startswith('spec_'))
def handle_specialization_selection_wrapper(call):
    # handler = DentistRegistrationHandler()
    dentist_handler.handle_specialization_selection(call)

# 4. Working hours selection (working_hours_ callbacks)
@bot.callback_query_handler(func=lambda call: call.data.startswith('working_hours_'))
def handle_working_hours_selection_wrapper(call):
    # handler = DentistRegistrationHandler()
    dentist_handler.handle_working_hours_selection(call)

# 5. Location selection callbacks
@bot.callback_query_handler(func=lambda call: call.data in ['request_gps_location', 'manual_location_selection'])
def handle_location_selection_wrapper(call):
    # handler = DentistRegistrationHandler()
    dentist_handler.handle_location_selection(call)

# 6. Region selection callbacks (for manual location)
@bot.callback_query_handler(func=lambda call: call.data.startswith('region_') and len(call.data.split('_')) == 2)
def handle_dentist_region_selection_wrapper(call):
    # handler = DentistRegistrationHandler()
    dentist_handler.handle_region_selection(call)

# 7. District selection callbacks (for manual location) 
@bot.callback_query_handler(func=lambda call: call.data.startswith('district_') and len(call.data.split('_')) == 3)
def handle_dentist_district_selection_wrapper(call):
    # handler = DentistRegistrationHandler()
    dentist_handler.handle_district_selection(call)

# ======= STATE-BASED MESSAGE HANDLERS =======

# 8. Dentist name input (text messages)
@bot.message_handler(func=lambda message: message.content_type == 'text' and 
                    DentistRegistrationHandler().check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_NAME.value))
def handle_dentist_name_input_wrapper(message):
    # handler = DentistRegistrationHandler()
    dentist_handler.handle_dentist_name_input(message)

# 9. Dentist phone input (text messages)
@bot.message_handler(func=lambda message: message.content_type == 'text' and 
                    DentistRegistrationHandler().check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_PHONE.value))
def handle_dentist_phone_text_wrapper(message):
    handler = DentistRegistrationHandler()
    handler.handle_dentist_phone_input(message)

# 10. Dentist phone input (contact sharing)
@bot.message_handler(func=lambda message: message.contact and 
                    DentistRegistrationHandler().check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_PHONE.value))
def handle_dentist_contact_wrapper(message):
    handler = DentistRegistrationHandler()
    handler.handle_dentist_phone_input(message)

# 11. Experience years input (text messages)
@bot.message_handler(func=lambda message: message.content_type == 'text' and 
                    DentistRegistrationHandler().check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_EXPERIENCE.value))
def handle_dentist_experience_input_wrapper(message):
    handler = DentistRegistrationHandler()
    handler.handle_experience_input(message)

# 12. Clinic name input (text messages)
@bot.message_handler(func=lambda message: message.content_type == 'text' and 
                    DentistRegistrationHandler().check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_CLINIC_NAME.value))
def handle_dentist_clinic_name_input_wrapper(message):
    handler = DentistRegistrationHandler()
    handler.handle_clinic_name_input(message)

# 13. Clinic address input (text messages)
@bot.message_handler(func=lambda message: message.content_type == 'text' and 
                    DentistRegistrationHandler().check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_CLINIC_ADDRESS.value))
def handle_dentist_clinic_address_input_wrapper(message):
    handler = DentistRegistrationHandler()
    handler.handle_clinic_address_input(message)

# 14. GPS location sharing (location messages)
@bot.message_handler(func=lambda message: message.location and 
                    DentistRegistrationHandler().check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_LOCATION.value))
def handle_dentist_gps_location_wrapper(message):
    handler = DentistRegistrationHandler()
    handler.handle_gps_location_input(message)

# 15. Work schedule input (text messages)
@bot.message_handler(func=lambda message: message.content_type == 'text' and 
                    DentistRegistrationHandler().check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_SCHEDULE.value))
def handle_dentist_schedule_input_wrapper(message):
    handler = DentistRegistrationHandler()
    handler.handle_schedule_input(message)

# 16. Services input (text messages)
@bot.message_handler(func=lambda message: message.content_type == 'text' and 
                    DentistRegistrationHandler().check_user_state(message.from_user.id, UserStateEnum.DENTIST_AWAITING_SERVICES.value))
def handle_dentist_services_input_wrapper(message):
    handler = DentistRegistrationHandler()
    handler.handle_services_input(message)