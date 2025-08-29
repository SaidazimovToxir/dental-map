from telebot import types
from datetime import datetime, timedelta
from typing import List
from app.core.utils.constants import CallbackPrefix, Emojis

class AppointmentKeyboard:
    def get_date_selection_keyboard(self, dentist_id: int, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get date selection keyboard for next 7 days"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        # Generate next 7 days (excluding Sundays)
        dates = []
        current_date = datetime.now().date()
        days_added = 0
        
        for i in range(14):  # Check 14 days to find 7 working days
            check_date = current_date + timedelta(days=i+1)
            # Skip Sundays (weekday 6)
            if check_date.weekday() != 6:
                dates.append(check_date)
                days_added += 1
                if days_added >= 7:
                    break
        
        # Create date buttons
        buttons = []
        for date in dates:
            if language == 'uz':
                weekdays = ['Du', 'Se', 'Ch', 'Pa', 'Ju', 'Sh', 'Ya']
                day_text = f"{weekdays[date.weekday()]} {date.strftime('%d.%m')}"
            else:
                weekdays = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
                day_text = f"{weekdays[date.weekday()]} {date.strftime('%d.%m')}"
            
            btn = types.InlineKeyboardButton(
                day_text,
                callback_data=f"date_{date.strftime('%Y%m%d')}"
            )
            buttons.append(btn)
        
        # Add buttons in rows of 2
        for i in range(0, len(buttons), 2):
            row = buttons[i:i+2]
            keyboard.row(*row)
        
        # Back button
        back_text = "🔙 Orqaga" if language == 'uz' else "🔙 Назад"
        back_btn = types.InlineKeyboardButton(back_text, callback_data="back_to_search")
        keyboard.add(back_btn)
        
        return keyboard

    def get_time_selection_keyboard(self, available_slots: List[datetime], dentist_id: int, 
                                  date_str: str, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get time selection keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=3)
        
        buttons = []
        for slot in available_slots:
            time_str = slot.strftime('%H:%M')
            callback_data = f"time_{slot.strftime('%H%M')}"
            
            btn = types.InlineKeyboardButton(
                time_str,
                callback_data=callback_data
            )
            buttons.append(btn)
        
        # Add buttons in rows of 3
        for i in range(0, len(buttons), 3):
            row = buttons[i:i+3]
            keyboard.row(*row)
        
        # Back to date selection
        back_text = "🔙 Boshqa kun tanlash" if language == 'uz' else "🔙 Выбрать другой день"
        back_btn = types.InlineKeyboardButton(
            back_text, 
            callback_data=f"back_to_dates_{dentist_id}"
        )
        keyboard.add(back_btn)
        
        return keyboard

    def get_confirmation_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get appointment confirmation keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            confirm_btn = types.InlineKeyboardButton(
                f"{Emojis.SUCCESS} Tasdiqlash",
                callback_data="confirm_appointment"
            )
            cancel_btn = types.InlineKeyboardButton(
                f"{Emojis.CANCELLED} Bekor qilish",
                callback_data="cancel_appointment"
            )
        else:
            confirm_btn = types.InlineKeyboardButton(
                f"{Emojis.SUCCESS} Подтвердить",
                callback_data="confirm_appointment"
            )
            cancel_btn = types.InlineKeyboardButton(
                f"{Emojis.CANCELLED} Отменить",
                callback_data="cancel_appointment"
            )
        
        keyboard.add(confirm_btn, cancel_btn)
        return keyboard

    def get_skip_complaint_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get keyboard to skip complaint"""
        keyboard = types.InlineKeyboardMarkup()
        
        if language == 'uz':
            skip_btn = types.InlineKeyboardButton(
                "⏭ O'tkazib yuborish",
                callback_data="skip_complaint"
            )
        else:
            skip_btn = types.InlineKeyboardButton(
                "⏭ Пропустить",
                callback_data="skip_complaint"
            )
        
        keyboard.add(skip_btn)
        return keyboard

    def get_appointment_actions_keyboard(self, appointment_id: int, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get keyboard with appointment actions"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            view_btn = types.InlineKeyboardButton(
                f"{Emojis.INFO} Ko'rish",
                callback_data=f"view_appointment_{appointment_id}"
            )
            appointments_btn = types.InlineKeyboardButton(
                f"{Emojis.APPOINTMENT} Qabullarim",
                callback_data="my_appointments"
            )
        else:
            view_btn = types.InlineKeyboardButton(
                f"{Emojis.INFO} Посмотреть",
                callback_data=f"view_appointment_{appointment_id}"
            )
            appointments_btn = types.InlineKeyboardButton(
                f"{Emojis.APPOINTMENT} Мои записи",
                callback_data="my_appointments"
            )
        
        keyboard.add(view_btn)
        keyboard.add(appointments_btn)
        
        return keyboard

    def get_my_appointments_keyboard(self, appointments: list, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get keyboard for user's appointments"""
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        
        for appointment in appointments:
            # Format appointment info for button
            date_str = appointment.appointment_date.strftime('%d.%m %H:%M')
            btn_text = f"📅 {date_str} - Dr. {appointment.dentist.full_name}"
            
            # Add status emoji
            if appointment.status.value == 'pending':
                btn_text = f"{Emojis.PENDING} " + btn_text
            elif appointment.status.value == 'confirmed':
                btn_text = f"{Emojis.CONFIRMED} " + btn_text
            elif appointment.status.value == 'completed':
                btn_text = f"{Emojis.COMPLETED} " + btn_text
            
            btn = types.InlineKeyboardButton(
                btn_text,
                callback_data=f"view_appointment_{appointment.id}"
            )
            keyboard.add(btn)
        
        # Add new appointment button
        if language == 'uz':
            new_btn = types.InlineKeyboardButton(
                f"{Emojis.SEARCH} Yangi qabul",
                callback_data="new_search"
            )
        else:
            new_btn = types.InlineKeyboardButton(
                f"{Emojis.SEARCH} Новая запись",
                callback_data="new_search"
            )
        
        keyboard.add(new_btn)
        return keyboard

    def get_appointment_detail_keyboard(self, appointment_id: int, can_cancel: bool, 
                                      can_review: bool, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get keyboard for appointment details"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        buttons = []
        
        if can_cancel:
            if language == 'uz':
                cancel_btn = types.InlineKeyboardButton(
                    f"{Emojis.CANCELLED} Bekor qilish",
                    callback_data=f"{CallbackPrefix.APPOINTMENT_CANCEL}{appointment_id}"
                )
            else:
                cancel_btn = types.InlineKeyboardButton(
                    f"{Emojis.CANCELLED} Отменить",
                    callback_data=f"{CallbackPrefix.APPOINTMENT_CANCEL}{appointment_id}"
                )
            buttons.append(cancel_btn)
        
        if can_review:
            if language == 'uz':
                review_btn = types.InlineKeyboardButton(
                    f"{Emojis.REVIEW} Sharh qoldirish",
                    callback_data=f"{CallbackPrefix.REVIEW_RATE}{appointment_id}"
                )
            else:
                review_btn = types.InlineKeyboardButton(
                    f"{Emojis.REVIEW} Оставить отзыв",
                    callback_data=f"{CallbackPrefix.REVIEW_RATE}{appointment_id}"
                )
            buttons.append(review_btn)
        
        # Add buttons to keyboard
        if len(buttons) == 1:
            keyboard.add(buttons[0])
        elif len(buttons) == 2:
            keyboard.add(buttons[0], buttons[1])
        
        # Back button
        if language == 'uz':
            back_btn = types.InlineKeyboardButton(
                "🔙 Qabullarim",
                callback_data="my_appointments"
            )
        else:
            back_btn = types.InlineKeyboardButton(
                "🔙 Мои записи",
                callback_data="my_appointments"
            )
        
        keyboard.add(back_btn)
        return keyboard

    def get_cancel_confirmation_keyboard(self, appointment_id: int, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get keyboard for cancel confirmation"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            confirm_btn = types.InlineKeyboardButton(
                f"{Emojis.CONFIRMED} Ha, bekor qilish",
                callback_data=f"confirm_cancel_{appointment_id}"
            )
            back_btn = types.InlineKeyboardButton(
                f"{Emojis.CANCELLED} Yo'q",
                callback_data=f"view_appointment_{appointment_id}"
            )
        else:
            confirm_btn = types.InlineKeyboardButton(
                f"{Emojis.CONFIRMED} Да, отменить",
                callback_data=f"confirm_cancel_{appointment_id}"
            )
            back_btn = types.InlineKeyboardButton(
                f"{Emojis.CANCELLED} Нет",
                callback_data=f"view_appointment_{appointment_id}"
            )
        
        keyboard.add(confirm_btn, back_btn)
        return keyboard

    def get_rating_keyboard(self, appointment_id: int, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get rating keyboard (1-5 stars)"""
        keyboard = types.InlineKeyboardMarkup(row_width=5)
        
        # Rating buttons
        rating_buttons = []
        for i in range(1, 6):
            stars = "⭐" * i + "☆" * (5-i)
            btn = types.InlineKeyboardButton(
                f"{i} {stars}",
                callback_data=f"rating_{appointment_id}_{i}"
            )
            rating_buttons.append(btn)
        
        keyboard.row(*rating_buttons)
        
        # Back button
        if language == 'uz':
            back_btn = types.InlineKeyboardButton(
                "🔙 Orqaga",
                callback_data=f"view_appointment_{appointment_id}"
            )
        else:
            back_btn = types.InlineKeyboardButton(
                "🔙 Назад",
                callback_data=f"view_appointment_{appointment_id}"
            )
        
        keyboard.add(back_btn)
        return keyboard