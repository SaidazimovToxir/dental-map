from telebot import types
from app.config.database import get_db_session
from app.presentation.handlers.base_handler import BaseHandler
from app.core.services import DentistService
from app.core.utils.constants import Emojis
from app.config.bot_config import bot


class DentistProfileHandler(BaseHandler):
    def __init__(self):
        super().__init__()

    def handle_dentist_profile(self, message: types.Message):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_telegram_id(message.from_user.id)
                
                if not dentist:
                    self.send_message(
                        chat_id=message.chat.id,
                        text="❌ Siz stomatolog sifatida ro'yxatdan o'tmagansiz",
                        reply_markup=None
                    )
                    return
                
                self._show_profile(message.chat.id, None, dentist)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "dentist_profile")

    def handle_dentist_profile_callback(self, call: types.CallbackQuery):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_telegram_id(call.from_user.id)
                
                if not dentist:
                    self.answer_callback_query(call.id, "Siz stomatolog sifatida ro'yxatdan o'tmagansiz", show_alert=True)
                    return
                
                self._show_profile(call.message.chat.id, call.message.message_id, dentist)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "dentist_profile_callback")

    def handle_edit_profile(self, call: types.CallbackQuery):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_telegram_id(call.from_user.id)
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text="⚙️ Qaysi ma'lumotni o'zgartirmoqchisiz?",
                    reply_markup=self._get_edit_options_keyboard()
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "edit_profile")

    def handle_edit_clinic_info(self, call: types.CallbackQuery):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_telegram_id(call.from_user.id)
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=f"🏥 Joriy klinika: {dentist.clinic_name}\n📍 Manzil: {dentist.clinic_address}\n\n🆕 Yangi klinika nomini kiriting:",
                    reply_markup=self._get_cancel_keyboard()
                )
                
                self.set_user_state(call.from_user.id, "AWAITING_CLINIC_UPDATE")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "edit_clinic_info")

    def handle_edit_services(self, call: types.CallbackQuery):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_telegram_id(call.from_user.id)
                
                current_services = "\n".join(dentist.services or [])
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=f"🦷 Joriy xizmatlar:\n{current_services}\n\n🆕 Yangi xizmatlar ro'yxatini kiriting:",
                    reply_markup=self._get_cancel_keyboard()
                )
                
                self.set_user_state(call.from_user.id, "AWAITING_SERVICES_UPDATE")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "edit_services")

    def handle_edit_working_hours(self, call: types.CallbackQuery):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_telegram_id(call.from_user.id)
                
                current_schedule = dentist.working_schedule or {}
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=f"⏰ Joriy jadval: {current_schedule.get('schedule', 'Belgilanmagan')}\n\n🆕 Yangi jadvalingizni kiriting:",
                    reply_markup=self._get_cancel_keyboard()
                )
                
                self.set_user_state(call.from_user.id, "AWAITING_SCHEDULE_UPDATE")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "edit_working_hours")

    def handle_edit_bio(self, call: types.CallbackQuery):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_telegram_id(call.from_user.id)
                
                current_bio = dentist.bio or "Kiritilmagan"
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=f"📝 Joriy tavsif: {current_bio}\n\n🆕 Yangi tavsif kiriting:",
                    reply_markup=self._get_cancel_keyboard()
                )
                
                self.set_user_state(call.from_user.id, "AWAITING_BIO_UPDATE")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "edit_bio")

    def handle_text_updates(self, message: types.Message):
        try:
            user_state = self.get_user_state(message.from_user.id)
            
            if not user_state:
                return
            
            with get_db_session() as db:
                dentist_service = DentistService(db)
                
                if user_state == "AWAITING_CLINIC_UPDATE":
                    clinic_name = message.text.strip()
                    if len(clinic_name) < 2:
                        self.send_message(message.chat.id, "❌ Klinika nomi juda qisqa")
                        return
                    
                    dentist_service.update_dentist_info(message.from_user.id, clinic_name=clinic_name)
                    self.clear_user_state(message.from_user.id)
                    
                    self.send_message(
                        chat_id=message.chat.id,
                        text=f"✅ Klinika nomi yangilandi: {clinic_name}",
                        reply_markup=self._get_profile_keyboard()
                    )
                
                elif user_state == "AWAITING_SERVICES_UPDATE":
                    services = [s.strip() for s in message.text.split('\n') if s.strip()]
                    if not services:
                        self.send_message(message.chat.id, "❌ Kamida bitta xizmat kiriting")
                        return
                    
                    dentist_service.update_dentist_info(message.from_user.id, services=services)
                    self.clear_user_state(message.from_user.id)
                    
                    self.send_message(
                        chat_id=message.chat.id,
                        text="✅ Xizmatlar ro'yxati yangilandi",
                        reply_markup=self._get_profile_keyboard()
                    )
                
                elif user_state == "AWAITING_SCHEDULE_UPDATE":
                    schedule = message.text.strip()
                    working_schedule = {"type": "regular", "schedule": schedule}
                    
                    dentist_service.update_dentist_info(message.from_user.id, working_schedule=working_schedule)
                    self.clear_user_state(message.from_user.id)
                    
                    self.send_message(
                        chat_id=message.chat.id,
                        text="✅ Ish jadvali yangilandi",
                        reply_markup=self._get_profile_keyboard()
                    )
                
                elif user_state == "AWAITING_BIO_UPDATE":
                    bio = message.text.strip()
                    
                    dentist_service.update_dentist_info(message.from_user.id, bio=bio)
                    self.clear_user_state(message.from_user.id)
                    
                    self.send_message(
                        chat_id=message.chat.id,
                        text="✅ Tavsif yangilandi",
                        reply_markup=self._get_profile_keyboard()
                    )

        except Exception as e:
            self.handle_error(e, message.from_user.id, "text_updates")

    def _show_profile(self, chat_id: int, message_id: int, dentist):
        try:
            status_emoji = {
                'pending': '⏳',
                'approved': '✅', 
                'rejected': '❌'
            }
            
            services_text = '\n'.join([f"• {service}" for service in (dentist.services or [])])
            if not services_text:
                services_text = "Kiritilmagan"
            
            schedule_text = "24/7"
            if dentist.working_schedule and dentist.working_schedule.get('type') == 'regular':
                schedule_text = dentist.working_schedule.get('schedule', 'Belgilanmagan')
            
            profile_text = f"""👨‍⚕️ <b>Stomatolog profili</b>

{status_emoji.get(dentist.status.value, '❓')} <b>Holat:</b> {dentist.status.value}

<b>📋 Asosiy ma'lumotlar:</b>
• Ism: {dentist.full_name}
• Telefon: {dentist.phone_number}
• Mutaxassislik: {dentist.specialization.value}
• Tajriba: {dentist.experience_years} yil

<b>🏥 Klinika:</b>
• Nom: {dentist.clinic_name}
• Manzil: {dentist.clinic_address}
• Lokatsiya: {dentist.region}, {dentist.district}

<b>⏰ Ish jadvali:</b>
{schedule_text}

<b>🦷 Xizmatlar:</b>
{services_text}

<b>📝 Tavsif:</b>
{dentist.bio or 'Kiritilmagan'}

<b>📊 Statistika:</b>
• Reyting: {dentist.average_rating or 0}/5 ⭐
• Qabullar soni: {dentist.appointments_count or 0}
• Sharhlar: {dentist.reviews_count or 0}"""

            if message_id:
                self.edit_message(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=profile_text,
                    reply_markup=self._get_profile_keyboard()
                )
            else:
                self.send_message(
                    chat_id=chat_id,
                    text=profile_text,
                    reply_markup=self._get_profile_keyboard()
                )

        except Exception as e:
            self.handle_error(e, None, "_show_profile")

    def _get_profile_keyboard(self):
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        edit_btn = types.InlineKeyboardButton("⚙️ Tahrirlash", callback_data="dentist_edit_profile")
        stats_btn = types.InlineKeyboardButton("📊 Statistika", callback_data="dentist_statistics")
        appointments_btn = types.InlineKeyboardButton("📅 Qabullar", callback_data="dentist_appointments")
        schedule_btn = types.InlineKeyboardButton("🗓 Jadval", callback_data="dentist_schedule")
        
        keyboard.add(edit_btn, stats_btn)
        keyboard.add(appointments_btn, schedule_btn)
        
        return keyboard

    def _get_edit_options_keyboard(self):
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        clinic_btn = types.InlineKeyboardButton("🏥 Klinika", callback_data="edit_clinic_info")
        services_btn = types.InlineKeyboardButton("🦷 Xizmatlar", callback_data="edit_services")
        schedule_btn = types.InlineKeyboardButton("⏰ Jadval", callback_data="edit_working_hours")
        bio_btn = types.InlineKeyboardButton("📝 Tavsif", callback_data="edit_bio")
        back_btn = types.InlineKeyboardButton("🔙 Orqaga", callback_data="dentist_profile")
        
        keyboard.add(clinic_btn, services_btn)
        keyboard.add(schedule_btn, bio_btn)
        keyboard.add(back_btn)
        
        return keyboard

    def _get_cancel_keyboard(self):
        keyboard = types.InlineKeyboardMarkup()
        cancel_btn = types.InlineKeyboardButton("❌ Bekor qilish", callback_data="dentist_profile")
        keyboard.add(cancel_btn)
        return keyboard


# Dentist profile command
@bot.message_handler(commands=['dentist_profile'])
def handle_dentist_profile_command(message):
    handler = DentistProfileHandler()
    handler.handle_dentist_profile(message)

# Dentist profile callback
@bot.callback_query_handler(func=lambda call: call.data == "dentist_profile")
def handle_dentist_profile_callback_wrapper(call):
    handler = DentistProfileHandler()
    handler.handle_dentist_profile_callback(call)

# Edit dentist profile
@bot.callback_query_handler(func=lambda call: call.data.startswith('dentist_edit_'))
def handle_dentist_edit_profile_wrapper(call):
    handler = DentistProfileHandler()
    handler.handle_edit_profile(call)