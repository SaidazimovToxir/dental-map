from telebot import types
from app.core.utils.constants import Emojis
from app.presentation.keyboards.base_keyboard import BaseKeyboard


class LocationKeyboard(BaseKeyboard):
    def __init__(self):
        super().__init__()

    def get_location_methods_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get location sharing methods keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        
        if language == 'uz':
            gps_btn = types.InlineKeyboardButton(
                f"{Emojis.LOCATION} GPS orqali ulashish",
                callback_data="request_gps_location"
            )
            manual_btn = types.InlineKeyboardButton(
                f"🗺 Qo'lda tanlash", 
                callback_data="manual_location_selection"
            )
        else:
            gps_btn = types.InlineKeyboardButton(
                f"{Emojis.LOCATION} Поделиться GPS",
                callback_data="request_gps_location"
            )
            manual_btn = types.InlineKeyboardButton(
                f"🗺 Выбрать вручную",
                callback_data="manual_location_selection"
            )
        
        keyboard.add(gps_btn)
        keyboard.add(manual_btn)
        
        return keyboard

    def get_regions_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get regions selection keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        # O'zbekiston viloyatlari
        regions = [
            ('toshkent_sh', 'Toshkent sh.' if language == 'uz' else 'г. Ташкент'),
            ('toshkent_vil', 'Toshkent vil.' if language == 'uz' else 'Ташкентская обл.'),
            ('samarqand', 'Samarqand' if language == 'uz' else 'Самарканд'),
            ('buxoro', 'Buxoro' if language == 'uz' else 'Бухара'),
            ('andijon', 'Andijon' if language == 'uz' else 'Андижан'),
            ('fargona', 'Farg\'ona' if language == 'uz' else 'Фергана'),
            ('namangan', 'Namangan' if language == 'uz' else 'Наманган'),
            ('qashqadaryo', 'Qashqadaryo' if language == 'uz' else 'Кашкадарья'),
            ('surxondaryo', 'Surxondaryo' if language == 'uz' else 'Сурхандарья'),
            ('jizzax', 'Jizzax' if language == 'uz' else 'Джизак'),
            ('sirdaryo', 'Sirdaryo' if language == 'uz' else 'Сырдарья'),
            ('xorazm', 'Xorazm' if language == 'uz' else 'Хорезм'),
            ('qoraqalpogiston', 'Qoraqalpog\'iston' if language == 'uz' else 'Каракалпакстан'),
            ('navoiy', 'Navoiy' if language == 'uz' else 'Навои')
        ]
        
        buttons = []
        for region_code, region_name in regions:
            btn = types.InlineKeyboardButton(
                region_name,
                callback_data=f"region_{region_code}"
            )
            buttons.append(btn)
        
        # Add buttons in pairs
        for i in range(0, len(buttons), 2):
            if i + 1 < len(buttons):
                keyboard.row(buttons[i], buttons[i + 1])
            else:
                keyboard.row(buttons[i])
        
        return keyboard

    def get_districts_keyboard(self, region_code: str, districts: list, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get districts selection keyboard for specific region"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        buttons = []
        for district in districts:
            btn = types.InlineKeyboardButton(
                district['name'],
                callback_data=f"district_{region_code}_{district['code']}"
            )
            buttons.append(btn)
        
        # Add buttons in pairs
        for i in range(0, len(buttons), 2):
            if i + 1 < len(buttons):
                keyboard.row(buttons[i], buttons[i + 1])
            else:
                keyboard.row(buttons[i])
        
        # Back to regions button
        back_text = "🔙 Viloyatlarga qaytish" if language == 'uz' else "🔙 Назад к областям"
        back_btn = types.InlineKeyboardButton(
            back_text,
            callback_data="back_to_regions"
        )
        keyboard.add(back_btn)
        
        return keyboard

    def get_location_confirmation_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get location confirmation keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            confirm_btn = types.InlineKeyboardButton(
                f"{Emojis.CONFIRMED} Tasdiqlash",
                callback_data="confirm_location"
            )
            change_btn = types.InlineKeyboardButton(
                f"🔄 O'zgartirish",
                callback_data="change_location"
            )
        else:
            confirm_btn = types.InlineKeyboardButton(
                f"{Emojis.CONFIRMED} Подтвердить",
                callback_data="confirm_location"
            )
            change_btn = types.InlineKeyboardButton(
                f"🔄 Изменить",
                callback_data="change_location"
            )
        
        keyboard.add(confirm_btn, change_btn)
        
        return keyboard

    def get_gps_share_keyboard(self, language: str = 'uz') -> types.ReplyKeyboardMarkup:
        """Get GPS location sharing keyboard"""
        keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        
        if language == 'uz':
            share_btn = types.KeyboardButton(
                f"{Emojis.LOCATION} Lokatsiyani ulashish",
                request_location=True
            )
            skip_btn = types.KeyboardButton("❌ O'tkazib yuborish")
        else:
            share_btn = types.KeyboardButton(
                f"{Emojis.LOCATION} Поделиться локацией",
                request_location=True
            )
            skip_btn = types.KeyboardButton("❌ Пропустить")
        
        keyboard.add(share_btn)
        keyboard.add(skip_btn)
        
        return keyboard