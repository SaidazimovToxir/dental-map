from telebot import types
import asyncio
from app.config.database import get_db_session
from app.core.utils.decorators import require_admin_permission
from app.presentation.handlers.admin.auth_handler import AdminAuthHandler
from app.presentation.texts.uzbek.admin_texts import AdminTextsUz
from app.core.services import UserService, DentistService
from app.core.utils.constants import Emojis
from app.core.utils.logger import get_logger
from app.config.bot_config import bot

logger = get_logger(__name__)


class BroadcastHandler(AdminAuthHandler):
    def __init__(self):
        super().__init__()
        self.texts = AdminTextsUz()

    @require_admin_permission('broadcast')
    def handle_broadcast_menu(self, message: types.Message):
        try:
            admin = self.get_admin_info(message.from_user.id)
            if not admin:
                return
            
            self.send_message(
                chat_id=message.chat.id,
                text=self.texts.get_broadcast_menu_message(),
                reply_markup=self._get_broadcast_keyboard(admin.language)
            )

        except Exception as e:
            self.handle_error(e, message.from_user.id, "broadcast_menu")

    @require_admin_permission('broadcast')
    def handle_select_broadcast_target(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            target = call.data.split('_')[2]  # broadcast_target_users
            self.update_user_data(call.from_user.id, 'broadcast_target', target)
            
            with get_db_session() as db:
                count = self._get_target_count(db, target)
                
                target_names = {
                    'users': 'Barcha foydalanuvchilar',
                    'dentists': 'Barcha stomatologlar',
                    'active_users': 'Faol foydalanuvchilar',
                    'premium_dentists': 'Premium stomatologlar',
                    'pending_dentists': 'Kutilayotgan stomatologlar'
                }
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=self.texts.get_broadcast_compose_message(
                        f"{target_names.get(target, target)} ({count} ta)"
                    ),
                    reply_markup=self._get_cancel_keyboard(admin.language)
                )
                
                self.set_user_state(call.from_user.id, "AWAITING_BROADCAST_MESSAGE")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "select_broadcast_target")

    def handle_broadcast_message_input(self, message: types.Message):
        try:
            if not self.check_user_state(message.from_user.id, "AWAITING_BROADCAST_MESSAGE"):
                return
            
            admin = self.get_admin_info(message.from_user.id)
            if not admin:
                return
            
            user_data = self.get_user_data(message.from_user.id)
            target = user_data.get('broadcast_target')
            
            if not target:
                self.send_message(message.chat.id, "Xatolik: Maqsad tanlanmagan")
                return
            
            # Store broadcast message
            self.update_user_data(message.from_user.id, 'broadcast_message', message.text)
            self.update_user_data(message.from_user.id, 'broadcast_message_id', message.message_id)
            
            with get_db_session() as db:
                count = self._get_target_count(db, target)
                
                self.send_message(
                    chat_id=message.chat.id,
                    text=self.texts.get_broadcast_preview_message(
                        target, message.text, count
                    ),
                    reply_markup=self._get_broadcast_confirm_keyboard(admin.language),
                    parse_mode='HTML'
                )
                
                self.set_user_state(message.from_user.id, "AWAITING_BROADCAST_CONFIRM")

        except Exception as e:
            self.handle_error(e, message.from_user.id, "broadcast_message_input")

    @require_admin_permission('broadcast')
    def handle_confirm_broadcast(self, call: types.CallbackQuery):
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            user_data = self.get_user_data(call.from_user.id)
            target = user_data.get('broadcast_target')
            message_text = user_data.get('broadcast_message')
            
            if not target or not message_text:
                self.answer_callback_query(call.id, "Xatolik: Ma'lumotlar topilmadi", show_alert=True)
                return
            
            self.edit_message(
                call.message.chat.id,
                call.message.message_id,
                f"{Emojis.LOADING} Xabar yuborilmoqda...",
                reply_markup=None
            )
            
            # Start broadcast in background
            asyncio.create_task(self._send_broadcast(
                admin.telegram_id, target, message_text, call.message.chat.id, call.message.message_id
            ))
            
            self.clear_user_state(call.from_user.id)
            self.clear_user_data(call.from_user.id)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "confirm_broadcast")

    async def _send_broadcast(self, admin_id: int, target: str, message_text: str, 
                            status_chat_id: int, status_message_id: int):
        try:
            with get_db_session() as db:
                recipients = self._get_recipients(db, target)
                
                sent_count = 0
                failed_count = 0
                
                for recipient in recipients:
                    try:
                        await bot.send_message(
                            recipient.telegram_id, 
                            message_text, 
                            parse_mode='HTML'
                        )
                        sent_count += 1
                        
                        # Small delay to avoid rate limits
                        await asyncio.sleep(0.1)
                        
                    except Exception as e:
                        failed_count += 1
                        logger.error(f"Failed to send broadcast to {recipient.telegram_id}: {e}")
                
                # Update status message
                status_text = self.texts.get_broadcast_sent_message(sent_count, failed_count)
                await bot.edit_message_text(
                    status_text,
                    chat_id=status_chat_id,
                    message_id=status_message_id,
                    parse_mode='HTML'
                )
                
                logger.info(f"Broadcast completed by admin {admin_id}: {sent_count} sent, {failed_count} failed")

        except Exception as e:
            logger.error(f"Broadcast failed: {e}")
            try:
                await bot.edit_message_text(
                    f"{Emojis.ERROR} Xabar yuborishda xatolik yuz berdi",
                    chat_id=status_chat_id,
                    message_id=status_message_id
                )
            except:
                pass

    def _get_target_count(self, db, target: str) -> int:
        if target == 'users':
            user_service = UserService(db)
            return user_service.get_total_count()
        elif target == 'dentists':
            dentist_service = DentistService(db)
            return dentist_service.get_total_count()
        elif target == 'active_users':
            user_service = UserService(db)
            return user_service.get_active_count()
        elif target == 'premium_dentists':
            dentist_service = DentistService(db)
            return dentist_service.get_premium_count()
        elif target == 'pending_dentists':
            dentist_service = DentistService(db)
            return dentist_service.get_pending_count()
        return 0

    def _get_recipients(self, db, target: str) -> list:
        if target == 'users':
            user_service = UserService(db)
            return user_service.get_all_active()
        elif target == 'dentists':
            dentist_service = DentistService(db)
            return dentist_service.get_all_approved()
        elif target == 'active_users':
            user_service = UserService(db)
            return user_service.get_recently_active()
        elif target == 'premium_dentists':
            dentist_service = DentistService(db)
            return dentist_service.get_premium_dentists()
        elif target == 'pending_dentists':
            dentist_service = DentistService(db)
            return dentist_service.get_pending_dentists()
        return []

    def _get_broadcast_keyboard(self, language: str = 'uz'):
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            users_btn = types.InlineKeyboardButton("👥 Foydalanuvchilar", callback_data="broadcast_target_users")
            dentists_btn = types.InlineKeyboardButton("🦷 Stomatologlar", callback_data="broadcast_target_dentists")
            active_btn = types.InlineKeyboardButton("🟢 Faol foydalanuvchilar", callback_data="broadcast_target_active_users")
            premium_btn = types.InlineKeyboardButton("💎 Premium stomatologlar", callback_data="broadcast_target_premium_dentists")
            pending_btn = types.InlineKeyboardButton("⏳ Kutilayotganlar", callback_data="broadcast_target_pending_dentists")
        else:
            users_btn = types.InlineKeyboardButton("👥 Пользователи", callback_data="broadcast_target_users")
            dentists_btn = types.InlineKeyboardButton("🦷 Стоматологи", callback_data="broadcast_target_dentists")
            active_btn = types.InlineKeyboardButton("🟢 Активные пользователи", callback_data="broadcast_target_active_users")
            premium_btn = types.InlineKeyboardButton("💎 Премиум стоматологи", callback_data="broadcast_target_premium_dentists")
            pending_btn = types.InlineKeyboardButton("⏳ Ожидающие", callback_data="broadcast_target_pending_dentists")
        
        keyboard.add(users_btn, dentists_btn)
        keyboard.add(active_btn, premium_btn)
        keyboard.add(pending_btn)
        
        return keyboard

    def _get_broadcast_confirm_keyboard(self, language: str = 'uz'):
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            confirm_btn = types.InlineKeyboardButton("✅ Yuborish", callback_data="broadcast_confirm")
            cancel_btn = types.InlineKeyboardButton("❌ Bekor qilish", callback_data="broadcast_cancel")
        else:
            confirm_btn = types.InlineKeyboardButton("✅ Отправить", callback_data="broadcast_confirm")
            cancel_btn = types.InlineKeyboardButton("❌ Отменить", callback_data="broadcast_cancel")
        
        keyboard.add(confirm_btn, cancel_btn)
        
        return keyboard

    def _get_cancel_keyboard(self, language: str = 'uz'):
        keyboard = types.InlineKeyboardMarkup()
        
        cancel_text = "❌ Bekor qilish" if language == 'uz' else "❌ Отменить"
        cancel_btn = types.InlineKeyboardButton(cancel_text, callback_data="broadcast_cancel")
        keyboard.add(cancel_btn)
        
        return keyboard


# Broadcast callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('admin_broadcast_'))
def handle_broadcast_menu_wrapper(call):
    handler = BroadcastHandler()
    handler.handle_broadcast_menu(call)

# Broadcast type selection callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('broadcast_type_'))
def handle_broadcast_type_wrapper(call):
    handler = BroadcastHandler()
    handler.handle_broadcast_type_selection(call)

# State-based message input for broadcast
@bot.message_handler(func=lambda msg: msg.content_type == 'text' and 
                    BroadcastHandler().check_user_state(msg.from_user.id, 'awaiting_broadcast_message'))
def handle_broadcast_message_input_wrapper(message):
    handler = BroadcastHandler()
    handler.handle_broadcast_message_input(message)