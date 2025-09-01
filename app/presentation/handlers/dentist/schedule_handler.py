from telebot import types
from datetime import datetime, timedelta, time
from app.config.database import get_db_session
from app.presentation.handlers.base_handler import BaseHandler
from app.core.services import DentistService, ScheduleService
from app.core.utils.constants import Emojis
from app.core.utils.helpers import format_date, format_time
import json
from app.config.bot_config import bot


class DentistScheduleHandler(BaseHandler):
    def __init__(self):
        super().__init__()

    def handle_dentist_schedule(self, message: types.Message):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_telegram_id(message.from_user.id)
                
                if not dentist:
                    self.send_message(message.chat.id, "❌ Siz stomatolog sifatida ro'yxatdan o'tmagansiz")
                    return
                
                self._show_schedule(message.chat.id, None, dentist, db)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "dentist_schedule")

    def handle_dentist_schedule_callback(self, call: types.CallbackQuery):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_telegram_id(call.from_user.id)
                
                if not dentist:
                    self.answer_callback_query(call.id, "Siz stomatolog sifatida ro'yxatdan o'tmagansiz", show_alert=True)
                    return
                
                self._show_schedule(call.message.chat.id, call.message.message_id, dentist, db)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "dentist_schedule_callback")

    def handle_add_schedule(self, call: types.CallbackQuery):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_telegram_id(call.from_user.id)
                
                # Show date selection for next 30 days
                dates = self._generate_available_dates(30)
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text="📅 Qaysi kunga jadval qo'shmoqchisiz?",
                    reply_markup=self._get_date_selection_keyboard(dates, "add")
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "add_schedule")

    def handle_date_selection(self, call: types.CallbackQuery):
        try:
            parts = call.data.split('_')  # schedule_date_add_2024-03-15
            action = parts[2]
            date_str = parts[3]
            
            if action == "add":
                self.update_user_data(call.from_user.id, 'selected_date', date_str)
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=f"🕐 {date_str} sanasi uchun bo'sh vaqtlarni kiriting:\n\nMasalan:\n09:00\n10:30\n14:00\n15:30",
                    reply_markup=self._get_predefined_times_keyboard()
                )
                
                self.set_user_state(call.from_user.id, "AWAITING_TIME_SLOTS")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "date_selection")

    def handle_predefined_times(self, call: types.CallbackQuery):
        try:
            time_template = call.data.split('_')[2]  # time_template_morning
            
            templates = {
                'morning': ['09:00', '09:30', '10:00', '10:30', '11:00', '11:30'],
                'afternoon': ['14:00', '14:30', '15:00', '15:30', '16:00', '16:30'],
                'evening': ['17:00', '17:30', '18:00', '18:30', '19:00', '19:30'],
                'full': ['09:00', '09:30', '10:00', '10:30', '11:00', '11:30',
                        '14:00', '14:30', '15:00', '15:30', '16:00', '16:30',
                        '17:00', '17:30', '18:00', '18:30', '19:00', '19:30']
            }
            
            time_slots = templates.get(time_template, [])
            user_data = self.get_user_data(call.from_user.id)
            selected_date = user_data.get('selected_date')
            
            if selected_date and time_slots:
                self._save_schedule_slots(call.from_user.id, selected_date, time_slots)
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=f"✅ {selected_date} uchun {len(time_slots)} ta vaqt qo'shildi",
                    reply_markup=self._get_back_to_schedule_keyboard()
                )
            
            self.clear_user_state(call.from_user.id)
            self.clear_user_data(call.from_user.id)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "predefined_times")

    def handle_custom_time_input(self, message: types.Message):
        try:
            if not self.check_user_state(message.from_user.id, "AWAITING_TIME_SLOTS"):
                return
            
            user_data = self.get_user_data(message.from_user.id)
            selected_date = user_data.get('selected_date')
            
            if not selected_date:
                self.send_message(message.chat.id, "❌ Avval sanani tanlang")
                return
            
            time_lines = message.text.strip().split('\n')
            valid_times = []
            
            for time_str in time_lines:
                time_str = time_str.strip()
                if self._validate_time_format(time_str):
                    valid_times.append(time_str)
            
            if not valid_times:
                self.send_message(message.chat.id, "❌ Hech qanday to'g'ri vaqt topilmadi. Format: HH:MM")
                return
            
            self._save_schedule_slots(message.from_user.id, selected_date, valid_times)
            
            self.send_message(
                chat_id=message.chat.id,
                text=f"✅ {selected_date} uchun {len(valid_times)} ta vaqt qo'shildi",
                reply_markup=self._get_back_to_schedule_keyboard()
            )
            
            self.clear_user_state(message.from_user.id)
            self.clear_user_data(message.from_user.id)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "custom_time_input")

    def handle_view_schedule(self, call: types.CallbackQuery):
        try:
            parts = call.data.split('_')  # view_schedule_2024-03-15
            date_str = parts[2]
            
            with get_db_session() as db:
                schedule_service = ScheduleService(db)
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_telegram_id(call.from_user.id)
                
                slots = schedule_service.get_daily_schedule(dentist.id, date_str)
                
                if not slots:
                    self.edit_message(
                        call.message.chat.id,
                        call.message.message_id,
                        f"📅 {date_str}\n\n❌ Bu kun uchun jadval yo'q",
                        reply_markup=self._get_back_to_schedule_keyboard()
                    )
                    return
                
                schedule_text = f"📅 <b>{date_str}</b>\n\n"
                
                for slot in slots:
                    status = "🟢" if slot.is_available else "🔴"
                    schedule_text += f"{status} {slot.start_time.strftime('%H:%M')}"
                    if not slot.is_available:
                        schedule_text += f" - Band"
                    schedule_text += "\n"
                
                self.edit_message(
                    call.message.chat.id,
                    call.message.message_id,
                    schedule_text,
                    reply_markup=self._get_schedule_actions_keyboard(date_str)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "view_schedule")

    def handle_delete_schedule(self, call: types.CallbackQuery):
        try:
            parts = call.data.split('_')  # delete_schedule_2024-03-15
            date_str = parts[2]
            
            with get_db_session() as db:
                schedule_service = ScheduleService(db)
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_telegram_id(call.from_user.id)
                
                deleted_count = schedule_service.delete_daily_schedule(dentist.id, date_str)
                
                self.edit_message(
                    call.message.chat.id,
                    call.message.message_id,
                    f"✅ {date_str} sanasidagi {deleted_count} ta vaqt o'chirildi",
                    reply_markup=self._get_back_to_schedule_keyboard()
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "delete_schedule")

    def _show_schedule(self, chat_id: int, message_id: int, dentist, db):
        try:
            schedule_service = ScheduleService(db)
            
            # Get upcoming scheduled days
            upcoming_days = schedule_service.get_upcoming_schedule_days(dentist.id, 7)
            
            if not upcoming_days:
                schedule_text = "📅 <b>Jadval</b>\n\n❌ Hech qanday jadval yo'q"
            else:
                schedule_text = "📅 <b>Jadval</b>\n\nYaqin kunlar:\n\n"
                
                for day in upcoming_days:
                    available_count = sum(1 for slot in day['slots'] if slot.is_available)
                    total_count = len(day['slots'])
                    
                    schedule_text += f"📅 {day['date']}\n"
                    schedule_text += f"   🟢 Bo'sh: {available_count}/{total_count}\n\n"
            
            keyboard = self._get_schedule_keyboard(upcoming_days)
            
            if message_id:
                self.edit_message(chat_id, message_id, schedule_text, keyboard)
            else:
                self.send_message(chat_id, schedule_text, keyboard)

        except Exception as e:
            self.handle_error(e, None, "_show_schedule")

    def _save_schedule_slots(self, user_id: int, date_str: str, time_slots: list):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                schedule_service = ScheduleService(db)
                dentist = dentist_service.get_by_telegram_id(user_id)
                
                schedule_service.add_daily_schedule(dentist.id, date_str, time_slots)

        except Exception as e:
            self.handle_error(e, user_id, "_save_schedule_slots")

    def _generate_available_dates(self, days_count: int):
        dates = []
        today = datetime.now().date()
        
        for i in range(1, days_count + 1):
            date = today + timedelta(days=i)
            dates.append(date.isoformat())
        
        return dates

    def _validate_time_format(self, time_str: str):
        try:
            time.fromisoformat(time_str)
            return True
        except ValueError:
            return False

    def _get_schedule_keyboard(self, upcoming_days):
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        add_btn = types.InlineKeyboardButton("➕ Jadval qo'shish", callback_data="add_schedule")
        keyboard.add(add_btn)
        
        # Show buttons for upcoming days
        for day in upcoming_days[:6]:  # Max 6 days
            view_btn = types.InlineKeyboardButton(
                f"👁 {day['date']}", 
                callback_data=f"view_schedule_{day['date']}"
            )
            keyboard.add(view_btn)
        
        back_btn = types.InlineKeyboardButton("🔙 Orqaga", callback_data="dentist_profile")
        keyboard.add(back_btn)
        
        return keyboard

    def _get_date_selection_keyboard(self, dates: list, action: str):
        keyboard = types.InlineKeyboardMarkup(row_width=3)
        
        buttons = []
        for date_str in dates[:21]:  # Max 21 dates
            date_obj = datetime.fromisoformat(date_str).date()
            day_name = date_obj.strftime('%d.%m')
            
            btn = types.InlineKeyboardButton(
                day_name,
                callback_data=f"schedule_date_{action}_{date_str}"
            )
            buttons.append(btn)
        
        # Add buttons in rows of 3
        for i in range(0, len(buttons), 3):
            row = buttons[i:i+3]
            keyboard.row(*row)
        
        back_btn = types.InlineKeyboardButton("🔙 Orqaga", callback_data="dentist_schedule")
        keyboard.add(back_btn)
        
        return keyboard

    def _get_predefined_times_keyboard(self):
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        morning_btn = types.InlineKeyboardButton("🌅 Ertalab (09:00-12:00)", callback_data="time_template_morning")
        afternoon_btn = types.InlineKeyboardButton("🌞 Tushdan keyin (14:00-17:00)", callback_data="time_template_afternoon")
        evening_btn = types.InlineKeyboardButton("🌆 Kechqurun (17:00-20:00)", callback_data="time_template_evening")
        full_btn = types.InlineKeyboardButton("📋 To'liq kun", callback_data="time_template_full")
        custom_btn = types.InlineKeyboardButton("✍️ O'zim kiritaman", callback_data="custom_times")
        
        keyboard.add(morning_btn, afternoon_btn)
        keyboard.add(evening_btn, full_btn)
        keyboard.add(custom_btn)
        
        return keyboard

    def _get_schedule_actions_keyboard(self, date_str: str):
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        delete_btn = types.InlineKeyboardButton("🗑 O'chirish", callback_data=f"delete_schedule_{date_str}")
        back_btn = types.InlineKeyboardButton("🔙 Orqaga", callback_data="dentist_schedule")
        
        keyboard.add(delete_btn, back_btn)
        
        return keyboard

    def _get_back_to_schedule_keyboard(self):
        keyboard = types.InlineKeyboardMarkup()
        back_btn = types.InlineKeyboardButton("🔙 Jadvalgа", callback_data="dentist_schedule")
        keyboard.add(back_btn)
        return keyboard


# Dentist schedule command
@bot.message_handler(commands=['schedule', 'my_schedule'])
def handle_dentist_schedule_command(message):
    handler = DentistScheduleHandler()
    handler.handle_dentist_schedule(message)

# Dentist schedule callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('schedule_'))
def handle_dentist_schedule_callback_wrapper(call):
    handler = DentistScheduleHandler()
    handler.handle_dentist_schedule_callback(call)

# Add schedule
@bot.callback_query_handler(func=lambda call: call.data.startswith('add_schedule_'))
def handle_add_schedule_wrapper(call):
    handler = DentistScheduleHandler()
    handler.handle_add_schedule(call)

# Edit schedule  
@bot.callback_query_handler(func=lambda call: call.data.startswith('edit_schedule_'))
def handle_edit_schedule_wrapper(call):
    handler = DentistScheduleHandler()
    handler.handle_edit_schedule(call)

# Delete schedule
@bot.callback_query_handler(func=lambda call: call.data.startswith('delete_schedule_'))
def handle_delete_schedule_wrapper(call):
    handler = DentistScheduleHandler()
    handler.handle_delete_schedule(call)