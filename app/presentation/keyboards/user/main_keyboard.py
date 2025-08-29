from telebot import types
from app.core.utils.constants import Emojis

class UserMainKeyboard:
    def get_main_keyboard(self, language: str = 'uz') -> types.ReplyKeyboardMarkup:
        """Get main menu keyboard for user"""
        keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
        
        if language == 'uz':
            search_btn = types.KeyboardButton(f"{Emojis.SEARCH} Stomatolog qidirish")
            appointments_btn = types.KeyboardButton(f"{Emojis.APPOINTMENT} Qabullarim")
            profile_btn = types.KeyboardButton(f"{Emojis.PROFILE} Profilim")
            settings_btn = types.KeyboardButton(f"{Emojis.SETTINGS} Sozlamalar")
        else:
            search_btn = types.KeyboardButton(f"{Emojis.SEARCH} Поиск стоматолога")
            appointments_btn = types.KeyboardButton(f"{Emojis.APPOINTMENT} Мои записи")
            profile_btn = types.KeyboardButton(f"{Emojis.PROFILE} Профиль")
            settings_btn = types.KeyboardButton(f"{Emojis.SETTINGS} Настройки")
        
        keyboard.add(search_btn)
        keyboard.add(appointments_btn, profile_btn)
        keyboard.add(settings_btn)
        
        return keyboard

    def get_back_keyboard(self, language: str = 'uz') -> types.ReplyKeyboardMarkup:
        """Get back button keyboard"""
        keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        
        if language == 'uz':
            back_btn = types.KeyboardButton("🔙 Orqaga")
        else:
            back_btn = types.KeyboardButton("🔙 Назад")
        
        keyboard.add(back_btn)
        return keyboard

    def get_cancel_keyboard(self, language: str = 'uz') -> types.ReplyKeyboardMarkup:
        """Get cancel button keyboard"""
        keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        
        if language == 'uz':
            cancel_btn = types.KeyboardButton("❌ Bekor qilish")
        else:
            cancel_btn = types.KeyboardButton("❌ Отменить")
        
        keyboard.add(cancel_btn)
        return keyboard