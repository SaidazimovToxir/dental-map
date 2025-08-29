from telebot import types
from datetime import datetime, timedelta
from app.core.utils.constants import Emojis
from app.presentation.keyboards.base_keyboard import BaseKeyboard
from app.core.models.appointment import AppointmentStatusEnum


class AppointmentKeyboard(BaseKeyboard):
    def __init__(self):
        super().__init__()

    def get_appointment_booking_keyboard(self, dentist_id: int, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get appointment booking start keyboard"""
        keyboard = types.InlineKeyboardMarkup()
        
        if language == 'uz':
            book_btn = types.InlineKeyboardButton(
                f"{Emojis.APPOINTMENT} Vaqt tanlash",
                callback_data=f"select_date_{dentist_id}"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Orqaga",
                callback_data=f"view_dentist_{dentist_id}"
            )
        else:
            book_btn = types.InlineKeyboardButton(
                f"{Emojis.APPOINTMENT} Выбрать время",
                callback_data=f"select_date_{dentist_id}"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Назад",
                callback_data=f"view_dentist_{dentist_id}"
            )
        
        keyboard.add(book_btn)
        keyboard.add(back_btn)
        
        return keyboard

    def get_date_selection_keyboard(self, dentist_id: int, available_dates: list, 
                                   language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get date selection keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        # Generate next 14 days
        today = datetime.now().date()
        dates = []
        
        for i in range(14):
            date = today + timedelta(days=i)
            if date.isoformat() in available_dates:
                if language == 'uz':
                    weekdays = ['Dush', 'Sesh', 'Chor', 'Pay', 'Jum', 'Shan', 'Yak']
                    months = ['Yan', 'Fev', 'Mar', 'Apr', 'May', 'Iyun', 'Iyul', 'Avg', 'Sen', 'Okt', 'Noy', 'Dek']
                    date_text = f"{weekdays[date.weekday()]}, {date.day} {months[date.month-1]}"
                else:
                    weekdays = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
                    months = ['Янв', 'Фев', 'Мар', 'Апр', 'Май', 'Июн', 'Июл', 'Авг', 'Сен', 'Окт', 'Ноя', 'Дек']
                    date_text = f"{weekdays[date.weekday()]}, {date.day} {months[date.month-1]}"
                
                btn = types.InlineKeyboardButton(
                    date_text,
                    callback_data=f"date_{dentist_id}_{date.isoformat()}"
                )
                dates.append(btn)
        
        # Add buttons in pairs
        for i in range(0, len(dates), 2):
            if i + 1 < len(dates):
                keyboard.row(dates[i], dates[i + 1])
            else:
                keyboard.row(dates[i])
        
        # Back button
        back_text = "🔙 Orqaga" if language == 'uz' else "🔙 Назад"
        back_btn = types.InlineKeyboardButton(
            back_text,
            callback_data=f"view_dentist_{dentist_id}"
        )
        keyboard.add(back_btn)
        
        return keyboard

    def get_time_selection_keyboard(self, dentist_id: int, selected_date: str, 
                                   available_times: list, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get time selection keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=3)
        
        time_buttons = []
        for time_slot in available_times:
            btn = types.InlineKeyboardButton(
                time_slot,
                callback_data=f"time_{dentist_id}_{selected_date}_{time_slot}"
            )
            time_buttons.append(btn)
        
        # Add time buttons in rows of 3
        for i in range(0, len(time_buttons), 3):
            row_buttons = time_buttons[i:i+3]
            keyboard.row(*row_buttons)
        
        # Back to date selection
        back_text = "🔙 Sanaga qaytish" if language == 'uz' else "🔙 К датам"
        back_btn = types.InlineKeyboardButton(
            back_text,
            callback_data=f"select_date_{dentist_id}"
        )
        keyboard.add(back_btn)
        
        return keyboard

    def get_appointment_confirmation_keyboard(self, dentist_id: int, selected_date: str, 
                                            selected_time: str, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get appointment confirmation keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            confirm_btn = types.InlineKeyboardButton(
                f"{Emojis.CONFIRMED} Tasdiqlash",
                callback_data=f"confirm_appointment_{dentist_id}_{selected_date}_{selected_time}"
            )
            change_btn = types.InlineKeyboardButton(
                "🔄 Vaqtni o'zgartirish",
                callback_data=f"select_date_{dentist_id}"
            )
            cancel_btn = types.InlineKeyboardButton(
                f"{Emojis.CANCELLED} Bekor qilish",
                callback_data=f"view_dentist_{dentist_id}"
            )
        else:
            confirm_btn = types.InlineKeyboardButton(
                f"{Emojis.CONFIRMED} Подтвердить",
                callback_data=f"confirm_appointment_{dentist_id}_{selected_date}_{selected_time}"
            )
            change_btn = types.InlineKeyboardButton(
                "🔄 Изменить время",
                callback_data=f"select_date_{dentist_id}"
            )
            cancel_btn = types.InlineKeyboardButton(
                f"{Emojis.CANCELLED} Отменить",
                callback_data=f"view_dentist_{dentist_id}"
            )
        
        keyboard.add(confirm_btn)
        keyboard.add(change_btn, cancel_btn)
        
        return keyboard

    def get_my_appointments_keyboard(self, appointments: list, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get my appointments list keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        
        for appointment in appointments[:10]:  # Show max 10 appointments
            status_emoji = self._get_status_emoji(appointment.status)
            btn_text = f"{status_emoji} Dr. {appointment.dentist.full_name} - {appointment.appointment_date.strftime('%d.%m.%Y %H:%M')}"
            
            btn = types.InlineKeyboardButton(
                btn_text,
                callback_data=f"view_appointment_{appointment.id}"
            )
            keyboard.add(btn)
        
        # Actions
        if language == 'uz':
            new_btn = types.InlineKeyboardButton(
                f"➕ Yangi qabul",
                callback_data="dentist_search"
            )
            history_btn = types.InlineKeyboardButton(
                "📋 Tarix",
                callback_data="appointment_history"
            )
        else:
            new_btn = types.InlineKeyboardButton(
                f"➕ Новая запись",
                callback_data="dentist_search"
            )
            history_btn = types.InlineKeyboardButton(
                "📋 История",
                callback_data="appointment_history"
            )
        
        keyboard.add(new_btn, history_btn)
        
        return keyboard

    def get_appointment_details_keyboard(self, appointment_id: int, status: AppointmentStatusEnum, 
                                       language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get appointment details keyboard"""
        keyboard = types.InlineKeyboardMarkup()
        
        # Actions based on status
        if status in [AppointmentStatusEnum.PENDING, AppointmentStatusEnum.CONFIRMED]:
            if language == 'uz':
                cancel_btn = types.InlineKeyboardButton(
                    f"{Emojis.CANCELLED} Bekor qilish",
                    callback_data=f"cancel_appointment_{appointment_id}"
                )
                reschedule_btn = types.InlineKeyboardButton(
                    "🔄 Vaqtni o'zgartirish",
                    callback_data=f"reschedule_appointment_{appointment_id}"
                )
            else:
                cancel_btn = types.InlineKeyboardButton(
                    f"{Emojis.CANCELLED} Отменить",
                    callback_data=f"cancel_appointment_{appointment_id}"
                )
                reschedule_btn = types.InlineKeyboardButton(
                    "🔄 Перенести",
                    callback_data=f"reschedule_appointment_{appointment_id}"
                )
            
            keyboard.add(cancel_btn, reschedule_btn)
        
        elif status == AppointmentStatusEnum.COMPLETED:
            if language == 'uz':
                review_btn = types.InlineKeyboardButton(
                    f"{Emojis.REVIEW} Baholash",
                    callback_data=f"rate_appointment_{appointment_id}"
                )
            else:
                review_btn = types.InlineKeyboardButton(
                    f"{Emojis.REVIEW} Оценить",
                    callback_data=f"rate_appointment_{appointment_id}"
                )
            keyboard.add(review_btn)
        
        # Back to appointments
        back_text = "🔙 Qabullarimga" if language == 'uz' else "🔙 К записям"
        back_btn = types.InlineKeyboardButton(
            back_text,
            callback_data="my_appointments"
        )
        keyboard.add(back_btn)
        
        return keyboard

    def get_appointment_actions_keyboard(self, appointments_count: int, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get appointment actions keyboard when no appointments"""
        keyboard = types.InlineKeyboardMarkup()
        
        if language == 'uz':
            search_btn = types.InlineKeyboardButton(
                f"{Emojis.SEARCH} Stomatolog qidirish",
                callback_data="dentist_search"
            )
        else:
            search_btn = types.InlineKeyboardButton(
                f"{Emojis.SEARCH} Найти стоматолога",
                callback_data="dentist_search"
            )
        
        keyboard.add(search_btn)
        
        return keyboard

    def get_cancellation_confirmation_keyboard(self, appointment_id: int, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get appointment cancellation confirmation keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            confirm_btn = types.InlineKeyboardButton(
                f"{Emojis.CONFIRMED} Ha, bekor qilish",
                callback_data=f"confirm_cancel_{appointment_id}"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Orqaga",
                callback_data=f"view_appointment_{appointment_id}"
            )
        else:
            confirm_btn = types.InlineKeyboardButton(
                f"{Emojis.CONFIRMED} Да, отменить",
                callback_data=f"confirm_cancel_{appointment_id}"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Назад",
                callback_data=f"view_appointment_{appointment_id}"
            )
        
        keyboard.add(confirm_btn, back_btn)
        
        return keyboard

    def _get_status_emoji(self, status: AppointmentStatusEnum) -> str:
        """Get emoji for appointment status"""
        status_emojis = {
            AppointmentStatusEnum.PENDING: Emojis.PENDING,
            AppointmentStatusEnum.CONFIRMED: Emojis.CONFIRMED,
            AppointmentStatusEnum.COMPLETED: Emojis.SUCCESS,
            AppointmentStatusEnum.CANCELLED: Emojis.CANCELLED,
            AppointmentStatusEnum.REJECTED: Emojis.CANCELLED
        }
        return status_emojis.get(status, "❓")