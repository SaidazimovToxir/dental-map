from telebot import types
from app.core.utils.constants import Emojis
from app.presentation.keyboards.base_keyboard import BaseKeyboard


class ProfileKeyboard(BaseKeyboard):
    def __init__(self):
        super().__init__()

    def get_profile_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get user profile main keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            edit_btn = types.InlineKeyboardButton(
                f"{Emojis.SETTINGS} Tahrirlash",
                callback_data="edit_profile"
            )
            appointments_btn = types.InlineKeyboardButton(
                f"{Emojis.APPOINTMENT} Qabullarim",
                callback_data="my_appointments"
            )
            reviews_btn = types.InlineKeyboardButton(
                f"{Emojis.REVIEW} Sharhlarim",
                callback_data="my_reviews"
            )
            settings_btn = types.InlineKeyboardButton(
                f"{Emojis.SETTINGS} Sozlamalar",
                callback_data="profile_settings"
            )
        else:
            edit_btn = types.InlineKeyboardButton(
                f"{Emojis.SETTINGS} Редактировать",
                callback_data="edit_profile"
            )
            appointments_btn = types.InlineKeyboardButton(
                f"{Emojis.APPOINTMENT} Мои записи",
                callback_data="my_appointments"
            )
            reviews_btn = types.InlineKeyboardButton(
                f"{Emojis.REVIEW} Мои отзывы",
                callback_data="my_reviews"
            )
            settings_btn = types.InlineKeyboardButton(
                f"{Emojis.SETTINGS} Настройки",
                callback_data="profile_settings"
            )
        
        keyboard.add(edit_btn, appointments_btn)
        keyboard.add(reviews_btn, settings_btn)
        
        return keyboard

    def get_edit_profile_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get profile editing options keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            name_btn = types.InlineKeyboardButton(
                "👤 Ism-familiya",
                callback_data="edit_name"
            )
            phone_btn = types.InlineKeyboardButton(
                f"{Emojis.PHONE} Telefon",
                callback_data="edit_phone"
            )
            location_btn = types.InlineKeyboardButton(
                f"{Emojis.LOCATION} Lokatsiya",
                callback_data="edit_location"
            )
            age_btn = types.InlineKeyboardButton(
                "🎂 Yosh",
                callback_data="edit_age"
            )
            gender_btn = types.InlineKeyboardButton(
                "👫 Jins",
                callback_data="edit_gender"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Orqaga",
                callback_data="user_profile"
            )
        else:
            name_btn = types.InlineKeyboardButton(
                "👤 Имя-фамилия",
                callback_data="edit_name"
            )
            phone_btn = types.InlineKeyboardButton(
                f"{Emojis.PHONE} Телефон",
                callback_data="edit_phone"
            )
            location_btn = types.InlineKeyboardButton(
                f"{Emojis.LOCATION} Локация",
                callback_data="edit_location"
            )
            age_btn = types.InlineKeyboardButton(
                "🎂 Возраст",
                callback_data="edit_age"
            )
            gender_btn = types.InlineKeyboardButton(
                "👫 Пол",
                callback_data="edit_gender"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Назад",
                callback_data="user_profile"
            )
        
        keyboard.add(name_btn, phone_btn)
        keyboard.add(location_btn, age_btn)
        keyboard.add(gender_btn)
        keyboard.add(back_btn)
        
        return keyboard

    def get_gender_selection_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get gender selection keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            male_btn = types.InlineKeyboardButton(
                "👨 Erkak",
                callback_data="gender_male"
            )
            female_btn = types.InlineKeyboardButton(
                "👩 Ayol",
                callback_data="gender_female"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Orqaga",
                callback_data="edit_profile"
            )
        else:
            male_btn = types.InlineKeyboardButton(
                "👨 Мужской",
                callback_data="gender_male"
            )
            female_btn = types.InlineKeyboardButton(
                "👩 Женский",
                callback_data="gender_female"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Назад",
                callback_data="edit_profile"
            )
        
        keyboard.add(male_btn, female_btn)
        keyboard.add(back_btn)
        
        return keyboard

    def get_age_selection_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get age selection keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=3)
        
        # Age ranges
        age_ranges = [
            ("18-25", "age_18_25"),
            ("26-35", "age_26_35"),
            ("36-45", "age_36_45"),
            ("46-55", "age_46_55"),
            ("56-65", "age_56_65"),
            ("65+", "age_65_plus")
        ]
        
        age_buttons = []
        for age_text, callback_data in age_ranges:
            btn = types.InlineKeyboardButton(
                age_text,
                callback_data=callback_data
            )
            age_buttons.append(btn)
        
        # Add buttons in rows of 3
        for i in range(0, len(age_buttons), 3):
            row_buttons = age_buttons[i:i+3]
            keyboard.row(*row_buttons)
        
        # Back button
        back_text = "🔙 Orqaga" if language == 'uz' else "🔙 Назад"
        back_btn = types.InlineKeyboardButton(
            back_text,
            callback_data="edit_profile"
        )
        keyboard.add(back_btn)
        
        return keyboard

    def get_profile_settings_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get profile settings keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            language_btn = types.InlineKeyboardButton(
                "🌐 Til o'zgartirish",
                callback_data="change_language"
            )
            notifications_btn = types.InlineKeyboardButton(
                "🔔 Bildirishnomalar",
                callback_data="notification_settings"
            )
            privacy_btn = types.InlineKeyboardButton(
                "🔒 Maxfiylik",
                callback_data="privacy_settings"
            )
            support_btn = types.InlineKeyboardButton(
                "📞 Yordam",
                callback_data="contact_support"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Orqaga",
                callback_data="user_profile"
            )
        else:
            language_btn = types.InlineKeyboardButton(
                "🌐 Изменить язык",
                callback_data="change_language"
            )
            notifications_btn = types.InlineKeyboardButton(
                "🔔 Уведомления",
                callback_data="notification_settings"
            )
            privacy_btn = types.InlineKeyboardButton(
                "🔒 Приватность",
                callback_data="privacy_settings"
            )
            support_btn = types.InlineKeyboardButton(
                "📞 Поддержка",
                callback_data="contact_support"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Назад",
                callback_data="user_profile"
            )
        
        keyboard.add(language_btn, notifications_btn)
        keyboard.add(privacy_btn, support_btn)
        keyboard.add(back_btn)
        
        return keyboard

    def get_notification_settings_keyboard(self, current_settings: dict, language: str = 'uz') -> types.InlineKeyboardMarkup:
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
                "🔙 Orqaga",
                callback_data="profile_settings"
            )
        else:
            appointment_reminder = "🔔" if current_settings.get('appointment_reminders', True) else "🔕"
            appointment_btn = types.InlineKeyboardButton(
                f"{appointment_reminder} Напоминания о записи",
                callback_data="toggle_appointment_reminders"
            )
            
            dentist_updates = "🔔" if current_settings.get('dentist_updates', True) else "🔕"
            dentist_btn = types.InlineKeyboardButton(
                f"{dentist_updates} Обновления стоматологов",
                callback_data="toggle_dentist_updates"
            )
            
            system_news = "🔔" if current_settings.get('system_news', True) else "🔕"
            system_btn = types.InlineKeyboardButton(
                f"{system_news} Системные новости",
                callback_data="toggle_system_news"
            )
            
            back_btn = types.InlineKeyboardButton(
                "🔙 Назад",
                callback_data="profile_settings"
            )
        
        keyboard.add(appointment_btn)
        keyboard.add(dentist_btn)
        keyboard.add(system_btn)
        keyboard.add(back_btn)
        
        return keyboard