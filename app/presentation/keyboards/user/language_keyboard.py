from telebot import types
from app.core.utils.constants import CallbackPrefix

class LanguageKeyboard:
    def get_language_selection_keyboard(self) -> types.InlineKeyboardMarkup:
        """Get language selection keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        uz_btn = types.InlineKeyboardButton(
            "🇺🇿 O'zbekcha", 
            callback_data=f"{CallbackPrefix.LANGUAGE_SELECT}uz"
        )
        
        ru_btn = types.InlineKeyboardButton(
            "🇷🇺 Русский", 
            callback_data=f"{CallbackPrefix.LANGUAGE_SELECT}ru"
        )
        
        keyboard.add(uz_btn, ru_btn)
        return keyboard

    def get_language_change_keyboard(self, current_language: str) -> types.InlineKeyboardMarkup:
        """Get keyboard for changing language"""
        keyboard = types.InlineKeyboardMarkup()
        
        if current_language != 'uz':
            uz_btn = types.InlineKeyboardButton(
                "🇺🇿 O'zbekcha", 
                callback_data=f"{CallbackPrefix.LANGUAGE_SELECT}uz"
            )
            keyboard.add(uz_btn)
        
        if current_language != 'ru':
            ru_btn = types.InlineKeyboardButton(
                "🇷🇺 Русский", 
                callback_data=f"{CallbackPrefix.LANGUAGE_SELECT}ru"
            )
            keyboard.add(ru_btn)
        
        return keyboard