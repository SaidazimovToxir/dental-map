from telebot import types
from app.config.database import get_db_session
from app.presentation.handlers.base_handler import BaseHandler
from app.presentation.keyboards.user.language_keyboard import LanguageKeyboard
from app.presentation.texts.uzbek.user_texts import UserTextsUz
from app.presentation.texts.russian.user_texts import UserTextsRu
from app.core.services import UserService
from app.core.utils.constants import Emojis
from app.config.bot_config import bot


class SettingsHandler(BaseHandler):
    def __init__(self):
        super().__init__()
        self.language_keyboard = LanguageKeyboard()
        self.texts_uz = UserTextsUz()
        self.texts_ru = UserTextsRu()

    def handle_settings(self, message: types.Message):
        """Handle settings request from message"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                self._show_settings(message.chat.id, None, user)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "settings")

    def handle_settings_callback(self, call: types.CallbackQuery):
        """Handle settings request from callback"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                self._show_settings(call.message.chat.id, call.message.message_id, user)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "settings_callback")

    def handle_language_change_request(self, call: types.CallbackQuery):
        """Handle language change request"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_language_change_message(),
                    reply_markup=self.language_keyboard.get_language_change_keyboard(user.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "language_change_request")

    def handle_language_selection(self, call: types.CallbackQuery):
        """Handle language selection"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                user_service = UserService(db)
                
                # Parse language from callback data
                language = call.data.split('_')[1]  # lang_uz or lang_ru
                
                # Update user language
                user_service.update_user_info(user.telegram_id, language=language)
                
                # Get texts for new language
                texts = self.texts_uz if language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_language_changed_message(language),
                    reply_markup=self._get_settings_keyboard(language)
                )
                
                self.log_user_action(user.telegram_id, f"LANGUAGE_CHANGED_{language.upper()}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "language_selection")

    def handle_notification_settings_request(self, call: types.CallbackQuery):
        """Handle notification settings request"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Get current notification settings
                notification_settings = user.notification_settings or {
                    'appointment_reminders': True,
                    'dentist_updates': True,
                    'system_news': True
                }
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_notification_settings_message(),
                    reply_markup=self._get_notification_settings_keyboard(notification_settings, user.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "notification_settings_request")

    def handle_toggle_notification(self, call: types.CallbackQuery):
        """Handle notification setting toggle"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                user_service = UserService(db)
                
                setting_type = call.data.replace('toggle_', '')
                current_settings = user.notification_settings or {
                    'appointment_reminders': True,
                    'dentist_updates': True,
                    'system_news': True
                }
                
                # Toggle the setting
                current_settings[setting_type] = not current_settings.get(setting_type, True)
                
                # Update user settings
                user_service.update_user_info(user.telegram_id, notification_settings=current_settings)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_notification_settings_message(),
                    reply_markup=self._get_notification_settings_keyboard(current_settings, user.language)
                )
                
                self.log_user_action(user.telegram_id, f"NOTIFICATION_TOGGLED_{setting_type.upper()}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "toggle_notification")

    def handle_privacy_settings_request(self, call: types.CallbackQuery):
        """Handle privacy settings request"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Get current privacy settings
                privacy_settings = user.privacy_settings or {
                    'show_profile_to_dentists': True,
                    'allow_review_replies': True,
                    'share_location_with_dentists': True
                }
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_privacy_settings_message(),
                    reply_markup=self._get_privacy_settings_keyboard(privacy_settings, user.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "privacy_settings_request")

    def handle_toggle_privacy(self, call: types.CallbackQuery):
        """Handle privacy setting toggle"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                user_service = UserService(db)
                
                setting_type = call.data.replace('privacy_', '')
                current_settings = user.privacy_settings or {
                    'show_profile_to_dentists': True,
                    'allow_review_replies': True,
                    'share_location_with_dentists': True
                }
                
                # Toggle the setting
                current_settings[setting_type] = not current_settings.get(setting_type, True)
                
                # Update user settings
                user_service.update_user_info(user.telegram_id, privacy_settings=current_settings)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_privacy_settings_message(),
                    reply_markup=self._get_privacy_settings_keyboard(current_settings, user.language)
                )
                
                self.log_user_action(user.telegram_id, f"PRIVACY_TOGGLED_{setting_type.upper()}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "toggle_privacy")

    def handle_about_bot(self, call: types.CallbackQuery):
        """Handle about bot request"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_about_bot_message(),
                    reply_markup=self._get_back_to_settings_keyboard(user.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "about_bot")

    def handle_help(self, call: types.CallbackQuery):
        """Handle help request"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_help_message(),
                    reply_markup=self._get_help_keyboard(user.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "help")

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

    def _show_settings(self, chat_id: int, message_id: int, user):
        """Show settings menu"""
        try:
            texts = self.texts_uz if user.language == 'uz' else self.texts_ru
            
            settings_text = texts.get_settings_message('uz')
            
            if message_id:
                self.edit_message(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=settings_text,
                    reply_markup=self._get_settings_keyboard(user.language)
                )
            else:
                self.send_message(
                    chat_id=chat_id,
                    text=settings_text,
                    reply_markup=self._get_settings_keyboard(user.language)
                )

        except Exception as e:
            self.handle_error(e, None, "_show_settings")

    def _get_settings_keyboard(self, language: str):
        """Get main settings keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            language_btn = types.InlineKeyboardButton(
                "🌐 Til o'zgartirish",
                callback_data="change_language_settings"
            )
            notifications_btn = types.InlineKeyboardButton(
                "🔔 Bildirishnomalar",
                callback_data="notification_settings"
            )
            privacy_btn = types.InlineKeyboardButton(
                "🔒 Maxfiylik",
                callback_data="privacy_settings"
            )
            about_btn = types.InlineKeyboardButton(
                "ℹ️ Bot haqida",
                callback_data="about_bot"
            )
            help_btn = types.InlineKeyboardButton(
                "❓ Yordam",
                callback_data="help_settings"
            )
            support_btn = types.InlineKeyboardButton(
                "📞 Qo'llab-quvvatlash",
                callback_data="contact_support"
            )
        else:
            language_btn = types.InlineKeyboardButton(
                "🌐 Изменить язык",
                callback_data="change_language_settings"
            )
            notifications_btn = types.InlineKeyboardButton(
                "🔔 Уведомления",
                callback_data="notification_settings"
            )
            privacy_btn = types.InlineKeyboardButton(
                "🔒 Приватность",
                callback_data="privacy_settings"
            )
            about_btn = types.InlineKeyboardButton(
                "ℹ️ О боте",
                callback_data="about_bot"
            )
            help_btn = types.InlineKeyboardButton(
                "❓ Помощь",
                callback_data="help_settings"
            )
            support_btn = types.InlineKeyboardButton(
                "📞 Поддержка",
                callback_data="contact_support"
            )
        
        keyboard.add(language_btn, notifications_btn)
        keyboard.add(privacy_btn, about_btn)
        keyboard.add(help_btn, support_btn)
        
        return keyboard

    def _get_notification_settings_keyboard(self, current_settings: dict, language: str):
        """Get notification settings keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        
        if language == 'uz':
            appointment_reminder = "🔔" if current_settings.get('appointment_reminders', True) else "🔕"
            appointment_btn = types.InlineKeyboardButton(
                f"{appointment_reminder} Qabul eslatmalari",
                callback_data="toggle_appointment_reminders"
            )
            
            dentist_updates = "🔔" if current_settings.get('dentist_updates', True) else "🔕"
            dentist_btn = types.InlineKeyboardButton(
                f"{dentist_updates} Stomatolog yangiliklari",
                callback_data="toggle_dentist_updates"
            )
            
            system_news = "🔔" if current_settings.get('system_news', True) else "🔕"
            system_btn = types.InlineKeyboardButton(
                f"{system_news} Tizim yangiliklari",
                callback_data="toggle_system_news"
            )
            
            back_btn = types.InlineKeyboardButton(
                "🔙 Sozlamalarga qaytish",
                callback_data="user_settings"
            )
        else:
            appointment_reminder = "🔔" if current_settings.get('appointment_reminders', True) else "🔕"
            appointment_btn = types.InlineKeyboardButton(
                f"{appointment_reminder} Напоминания о записи",
                callback_data="toggle_appointment_reminders"
            )
            
            dentist_updates = "🔔" if current_settings.get('dentist_updates', True) else "🔕"
            dentist_btn = types.InlineKeyboardButton(
                f"{dentist_updates} Новости стоматологов",
                callback_data="toggle_dentist_updates"
            )
            
            system_news = "🔔" if current_settings.get('system_news', True) else "🔕"
            system_btn = types.InlineKeyboardButton(
                f"{system_news} Системные новости",
                callback_data="toggle_system_news"
            )
            
            back_btn = types.InlineKeyboardButton(
                "🔙 К настройкам",
                callback_data="user_settings"
            )
        
        keyboard.add(appointment_btn)
        keyboard.add(dentist_btn)
        keyboard.add(system_btn)
        keyboard.add(back_btn)
        
        return keyboard

    def _get_privacy_settings_keyboard(self, current_settings: dict, language: str):
        """Get privacy settings keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        
        if language == 'uz':
            show_profile = "👁" if current_settings.get('show_profile_to_dentists', True) else "🙈"
            profile_btn = types.InlineKeyboardButton(
                f"{show_profile} Profilni stomatologlarga ko'rsatish",
                callback_data="privacy_show_profile_to_dentists"
            )
            
            allow_replies = "💬" if current_settings.get('allow_review_replies', True) else "🔇"
            replies_btn = types.InlineKeyboardButton(
                f"{allow_replies} Sharhlarga javobga ruxsat",
                callback_data="privacy_allow_review_replies"
            )
            
            share_location = "📍" if current_settings.get('share_location_with_dentists', True) else "🚫"
            location_btn = types.InlineKeyboardButton(
                f"{share_location} Lokatsiyani ulashish",
                callback_data="privacy_share_location_with_dentists"
            )
            
            back_btn = types.InlineKeyboardButton(
                "🔙 Sozlamalarga qaytish",
                callback_data="user_settings"
            )
        else:
            show_profile = "👁" if current_settings.get('show_profile_to_dentists', True) else "🙈"
            profile_btn = types.InlineKeyboardButton(
                f"{show_profile} Показывать профиль стоматологам",
                callback_data="privacy_show_profile_to_dentists"
            )
            
            allow_replies = "💬" if current_settings.get('allow_review_replies', True) else "🔇"
            replies_btn = types.InlineKeyboardButton(
                f"{allow_replies} Разрешить ответы на отзывы",
                callback_data="privacy_allow_review_replies"
            )
            
            share_location = "📍" if current_settings.get('share_location_with_dentists', True) else "🚫"
            location_btn = types.InlineKeyboardButton(
                f"{share_location} Делиться локацией",
                callback_data="privacy_share_location_with_dentists"
            )
            
            back_btn = types.InlineKeyboardButton(
                "🔙 К настройкам",
                callback_data="user_settings"
            )
        
        keyboard.add(profile_btn)
        keyboard.add(replies_btn)
        keyboard.add(location_btn)
        keyboard.add(back_btn)
        
        return keyboard

    def _get_back_to_settings_keyboard(self, language: str):
        """Get back to settings keyboard"""
        keyboard = types.InlineKeyboardMarkup()
        
        back_text = "🔙 Sozlamalarga qaytish" if language == 'uz' else "🔙 К настройкам"
        back_btn = types.InlineKeyboardButton(
            back_text,
            callback_data="user_settings"
        )
        keyboard.add(back_btn)
        
        return keyboard

    def _get_help_keyboard(self, language: str):
        """Get help keyboard with useful links"""
        keyboard = types.InlineKeyboardMarkup()
        
        if language == 'uz':
            contact_btn = types.InlineKeyboardButton(
                "📞 Qo'llab-quvvatlash",
                callback_data="contact_support"
            )
            faq_btn = types.InlineKeyboardButton(
                "❓ Tez-tez so'raladigan savollar",
                url="https://t.me/dentalmap_faq"
            )
        else:
            contact_btn = types.InlineKeyboardButton(
                "📞 Поддержка", 
                callback_data="contact_support"
            )
            faq_btn = types.InlineKeyboardButton(
                "❓ Часто задаваемые вопросы",
                url="https://t.me/dentalmap_faq"
            )
        
        keyboard.add(contact_btn)
        keyboard.add(faq_btn)
        keyboard.add(self._get_back_to_settings_keyboard(language).keyboard[0][0])
        
        return keyboard

# Settings command
@bot.message_handler(commands=['settings'])
def handle_settings_command(message):
    handler = SettingsHandler()
    handler.handle_settings(message)

# Settings button from main keyboard  
@bot.message_handler(func=lambda msg: msg.text and "⚙️" in msg.text and 
                    ("Sozlamalar" in msg.text or "Настройки" in msg.text))
def handle_settings_button(message):
    handler = SettingsHandler()
    handler.handle_settings(message)

# Language change settings
@bot.callback_query_handler(func=lambda call: call.data == "change_language_settings")
def handle_language_change_request_wrapper(call):
    handler = SettingsHandler()
    handler.handle_language_change_request(call)

# Notification settings
@bot.callback_query_handler(func=lambda call: call.data == "notification_settings")
def handle_notification_settings_wrapper(call):
    handler = SettingsHandler()
    handler.handle_notification_settings(call)

# Privacy settings
@bot.callback_query_handler(func=lambda call: call.data == "privacy_settings")
def handle_privacy_settings_wrapper(call):
    handler = SettingsHandler()
    handler.handle_privacy_settings(call)

# About bot
@bot.callback_query_handler(func=lambda call: call.data == "about_bot")
def handle_about_bot_wrapper(call):
    handler = SettingsHandler()
    handler.handle_about_bot(call)

# Help settings
@bot.callback_query_handler(func=lambda call: call.data == "help_settings")
def handle_help_settings_wrapper(call):
    handler = SettingsHandler()
    handler.handle_help_settings(call)

# Contact support
@bot.callback_query_handler(func=lambda call: call.data == "contact_support")
def handle_contact_support_wrapper(call):
    handler = SettingsHandler()
    handler.handle_contact_support(call)

# Back to user settings
@bot.callback_query_handler(func=lambda call: call.data == "user_settings")
def handle_user_settings_wrapper(call):
    handler = SettingsHandler()
    handler.handle_settings_callback(call)

# Notification toggles
@bot.callback_query_handler(func=lambda call: call.data == "toggle_appointment_reminders")
def handle_toggle_appointment_reminders_wrapper(call):
    handler = SettingsHandler()
    handler.handle_toggle_appointment_reminders(call)

@bot.callback_query_handler(func=lambda call: call.data == "toggle_dentist_updates")
def handle_toggle_dentist_updates_wrapper(call):
    handler = SettingsHandler()
    handler.handle_toggle_dentist_updates(call)

@bot.callback_query_handler(func=lambda call: call.data == "toggle_system_news")
def handle_toggle_system_news_wrapper(call):
    handler = SettingsHandler()
    handler.handle_toggle_system_news(call)

# Privacy toggles
@bot.callback_query_handler(func=lambda call: call.data == "privacy_show_profile_to_dentists")
def handle_privacy_show_profile_wrapper(call):
    handler = SettingsHandler()
    handler.handle_privacy_show_profile(call)

@bot.callback_query_handler(func=lambda call: call.data == "privacy_allow_review_replies")
def handle_privacy_allow_replies_wrapper(call):
    handler = SettingsHandler()
    handler.handle_privacy_allow_replies(call)

@bot.callback_query_handler(func=lambda call: call.data == "privacy_share_location_with_dentists")
def handle_privacy_share_location_wrapper(call):
    handler = SettingsHandler()
    handler.handle_privacy_share_location(call)