from telebot import types
from app.core.utils.constants import CallbackPrefix

class LanguageKeyboard:
    def get_language_selection_keyboard(self) -> types.InlineKeyboardMarkup:
        """Get language selection keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        uz_btn = types.InlineKeyboardButton(
            "🇺🇿 O'zbekcha", 
            callback_data="lang_uz"
        )
        
        ru_btn = types.InlineKeyboardButton(
            "🇷🇺 Русский", 
            callback_data="lang_ru"
        )
        
        keyboard.add(uz_btn, ru_btn)
        return keyboard

    def get_language_change_keyboard(self, current_language: str) -> types.InlineKeyboardMarkup:
        """Get keyboard for changing language"""
        keyboard = types.InlineKeyboardMarkup()
        
        if current_language != 'uz':
            uz_btn = types.InlineKeyboardButton(
                "🇺🇿 O'zbekcha", 
                callback_data="lang_uz"
            )
            keyboard.add(uz_btn)
        
        if current_language != 'ru':
            ru_btn = types.InlineKeyboardButton(
                "🇷🇺 Русский", 
                callback_data="lang_ru"
            )
            keyboard.add(ru_btn)
        
        return keyboard

    def get_restart_keyboard(self, language: str) -> types.InlineKeyboardMarkup:
        """Get keyboard for restarting registration"""
        keyboard = types.InlineKeyboardMarkup()
        
        if language == 'uz':
            restart_btn = types.InlineKeyboardButton(
                "🔄 Qaytadan boshlash", 
                callback_data="restart_registration"
            )
        else:
            restart_btn = types.InlineKeyboardButton(
                "🔄 Начать заново", 
                callback_data="restart_registration"
            )
        
        keyboard.add(restart_btn)
        return keyboard