from typing import Optional, Dict, Any
from app.config.bot_config import bot
from app.core.models.notification import Notification, NotificationTargetEnum
from app.core.utils.logger import get_logger
import telebot

logger = get_logger(__name__)

def send_telegram_notification(notification: Notification) -> bool:
    """Send notification via Telegram"""
    try:
        target_id = _get_target_telegram_id(notification)
        if not target_id:
            logger.error(f"No target Telegram ID found for notification {notification.id}")
            return False
        
        # Prepare message
        message = f"<b>{notification.title}</b>\n\n{notification.message}"
        
        # Handle extra data (buttons, etc.)
        reply_markup = _build_inline_keyboard(notification.extra_data)
        
        # Send message
        bot.send_message(
            chat_id=target_id,
            text=message,
            parse_mode='HTML',
            reply_markup=reply_markup,
            disable_web_page_preview=True
        )
        
        logger.info(f"Notification {notification.id} sent successfully to {target_id}")
        return True
        
    except telebot.apihelper.ApiTelegramException as e:
        logger.error(f"Telegram API error sending notification {notification.id}: {e}")
        return False
    except Exception as e:
        logger.error(f"Error sending notification {notification.id}: {e}")
        return False

def send_broadcast_notification(notification: Notification) -> Dict[str, int]:
    """Send broadcast notification to multiple users"""
    results = {"sent": 0, "failed": 0}
    
    try:
        target_ids = _get_broadcast_target_ids(notification)
        
        message = f"<b>{notification.title}</b>\n\n{notification.message}"
        reply_markup = _build_inline_keyboard(notification.extra_data)
        
        for target_id in target_ids:
            try:
                bot.send_message(
                    chat_id=target_id,
                    text=message,
                    parse_mode='HTML',
                    reply_markup=reply_markup,
                    disable_web_page_preview=True
                )
                results["sent"] += 1
                
            except telebot.apihelper.ApiTelegramException as e:
                if e.error_code == 403:  # User blocked bot
                    logger.warning(f"User {target_id} blocked the bot")
                else:
                    logger.error(f"Telegram API error for user {target_id}: {e}")
                results["failed"] += 1
                
            except Exception as e:
                logger.error(f"Error sending to user {target_id}: {e}")
                results["failed"] += 1
        
        logger.info(f"Broadcast notification {notification.id}: {results['sent']} sent, {results['failed']} failed")
        
    except Exception as e:
        logger.error(f"Error in broadcast notification {notification.id}: {e}")
        
    return results

# app/infrastructure/notifications/notification_sender.py da o'zgartirilishi kerak

def _get_target_telegram_id(notification: Notification) -> Optional[int]:
    """Get target Telegram ID from notification"""
    if notification.target_type == NotificationTargetEnum.USER and notification.user_id:
        return _get_user_telegram_id(notification.user_id)
    
    elif notification.target_type == NotificationTargetEnum.DENTIST and notification.dentist_id:
        return _get_dentist_telegram_id(notification.dentist_id)
    
    elif notification.target_type == NotificationTargetEnum.ADMIN:
        # Agar specific admin ID berilgan bo'lsa, shu adminga yuborish
        if notification.extra_data and 'admin_id' in notification.extra_data:
            return _get_admin_telegram_id(notification.extra_data['admin_id'])
        else:
            # Agar specific admin yo'q bo'lsa, monitoring gruppaga yuborish
            from app.config.settings import settings
            return settings.telegram.monitoring_group_id
    
    return None

def _get_admin_telegram_id(admin_id: int) -> Optional[int]:
    """Get admin's Telegram ID"""
    try:
        from app.config.database import get_db_session
        from app.core.repositories.admin_repository import AdminRepository
        
        with get_db_session() as db:
            admin_repo = AdminRepository(db)
            admin = admin_repo.get_by_id(admin_id)
            return admin.telegram_id if admin else None
            
    except Exception as e:
        logger.error(f"Error getting admin telegram_id for admin {admin_id}: {e}")
        return None

def _get_target_telegram_id(notification: Notification) -> Optional[int]:
    """Get target Telegram ID from notification"""
    if notification.target_type == NotificationTargetEnum.USER and notification.user_id:
        return _get_user_telegram_id(notification.user_id)
    
    elif notification.target_type == NotificationTargetEnum.DENTIST and notification.dentist_id:
        return _get_dentist_telegram_id(notification.dentist_id)
    
    elif notification.target_type == NotificationTargetEnum.ADMIN:
        # Agar specific admin ID berilgan bo'lsa
        if notification.extra_data and 'admin_id' in notification.extra_data:
            return _get_admin_telegram_id(notification.extra_data['admin_id'])
        else:
            # Monitoring gruppaga yuborish
            from app.config.settings import settings
            return settings.telegram.monitoring_group_id
    
    return None

# Agar barcha adminlarga yuborish kerak bo'lsa (broadcast)
def send_admin_broadcast_notification(notification: Notification) -> Dict[str, int]:
    """Send notification to all active admins"""
    results = {"sent": 0, "failed": 0}
    
    try:
        from app.config.database import get_db_session
        from app.core.repositories.admin_repository import AdminRepository
        
        with get_db_session() as db:
            admin_repo = AdminRepository(db)
            active_admins = admin_repo.get_active_admins()
            
            message = f"<b>{notification.title}</b>\n\n{notification.message}"
            reply_markup = _build_inline_keyboard(notification.extra_data)
            
            for admin in active_admins:
                try:
                    bot.send_message(
                        chat_id=admin.telegram_id,
                        text=message,
                        parse_mode='HTML',
                        reply_markup=reply_markup,
                        disable_web_page_preview=True
                    )
                    results["sent"] += 1
                    
                except Exception as e:
                    logger.error(f"Error sending to admin {admin.id}: {e}")
                    results["failed"] += 1
        
        logger.info(f"Admin broadcast notification {notification.id}: {results['sent']} sent, {results['failed']} failed")
        
    except Exception as e:
        logger.error(f"Error in admin broadcast notification {notification.id}: {e}")
    
    return results

def _get_user_telegram_id(user_id: int) -> Optional[int]:
    """Get user's Telegram ID"""
    try:
        from app.config.database import get_db_session
        from app.core.repositories.user_repository import UserRepository
        
        with get_db_session() as db:
            user_repo = UserRepository(db)
            user = user_repo.get_by_id(user_id)
            return user.telegram_id if user else None
            
    except Exception as e:
        logger.error(f"Error getting user telegram_id for user {user_id}: {e}")
        return None

def _get_dentist_telegram_id(dentist_id: int) -> Optional[int]:
    """Get dentist's Telegram ID"""
    try:
        from app.config.database import get_db_session
        from app.core.repositories.dentist_repository import DentistRepository
        
        with get_db_session() as db:
            dentist_repo = DentistRepository(db)
            dentist = dentist_repo.get_by_id(dentist_id)
            return dentist.telegram_id if dentist else None
            
    except Exception as e:
        logger.error(f"Error getting dentist telegram_id for dentist {dentist_id}: {e}")
        return None

def _get_broadcast_target_ids(notification: Notification) -> list:
    """Get list of target IDs for broadcast notification"""
    try:
        from app.config.database import get_db_session
        from app.core.repositories.user_repository import UserRepository
        from app.core.repositories.dentist_repository import DentistRepository
        
        with get_db_session() as db:
            if notification.target_type == NotificationTargetEnum.ALL_USERS:
                user_repo = UserRepository(db)
                users = user_repo.get_all()
                return [user.telegram_id for user in users if user.telegram_id]
            
            elif notification.target_type == NotificationTargetEnum.ALL_DENTISTS:
                dentist_repo = DentistRepository(db)
                dentists = dentist_repo.get_approved_dentists()
                return [dentist.telegram_id for dentist in dentists if dentist.telegram_id]
            
            return []
            
    except Exception as e:
        logger.error(f"Error getting broadcast target IDs: {e}")
        return []

def _build_inline_keyboard(extra_data: Optional[Dict[str, Any]]) -> Optional[telebot.types.InlineKeyboardMarkup]:
    """Build inline keyboard from extra_data"""
    if not extra_data or 'buttons' not in extra_data:
        return None
    
    try:
        markup = telebot.types.InlineKeyboardMarkup()
        buttons_data = extra_data['buttons']
        
        if isinstance(buttons_data, list):
            for row in buttons_data:
                if isinstance(row, list):
                    # Row of buttons
                    button_row = []
                    for button in row:
                        if isinstance(button, dict) and 'text' in button:
                            if 'callback_data' in button:
                                btn = telebot.types.InlineKeyboardButton(
                                    text=button['text'],
                                    callback_data=button['callback_data']
                                )
                            elif 'url' in button:
                                btn = telebot.types.InlineKeyboardButton(
                                    text=button['text'],
                                    url=button['url']
                                )
                            else:
                                continue
                            button_row.append(btn)
                    
                    if button_row:
                        markup.row(*button_row)
                
                elif isinstance(row, dict) and 'text' in row:
                    # Single button
                    if 'callback_data' in row:
                        btn = telebot.types.InlineKeyboardButton(
                            text=row['text'],
                            callback_data=row['callback_data']
                        )
                    elif 'url' in row:
                        btn = telebot.types.InlineKeyboardButton(
                            text=row['text'],
                            url=row['url']
                        )
                    else:
                        continue
                    
                    markup.row(btn)
        
        return markup if markup.keyboard else None
        
    except Exception as e:
        logger.error(f"Error building inline keyboard: {e}")
        return None

def send_custom_message(telegram_id: int, message: str, parse_mode: str = 'HTML',
                       buttons: Optional[list] = None, disable_notification: bool = False) -> bool:
    """Send custom message to specific user"""
    try:
        reply_markup = None
        
        if buttons:
            reply_markup = _build_inline_keyboard({'buttons': buttons})
        
        bot.send_message(
            chat_id=telegram_id,
            text=message,
            parse_mode=parse_mode,
            reply_markup=reply_markup,
            disable_web_page_preview=True,
            disable_notification=disable_notification
        )
        
        return True
        
    except Exception as e:
        logger.error(f"Error sending custom message to {telegram_id}: {e}")
        return False

def send_photo_message(telegram_id: int, photo_path: str, caption: str = "",
                      buttons: Optional[list] = None) -> bool:
    """Send photo message"""
    try:
        reply_markup = None
        
        if buttons:
            reply_markup = _build_inline_keyboard({'buttons': buttons})
        
        with open(photo_path, 'rb') as photo:
            bot.send_photo(
                chat_id=telegram_id,
                photo=photo,
                caption=caption,
                parse_mode='HTML',
                reply_markup=reply_markup
            )
        
        return True
        
    except Exception as e:
        logger.error(f"Error sending photo message to {telegram_id}: {e}")
        return False

def send_document_message(telegram_id: int, document_path: str, caption: str = "",
                         buttons: Optional[list] = None) -> bool:
    """Send document message"""
    try:
        reply_markup = None
        
        if buttons:
            reply_markup = _build_inline_keyboard({'buttons': buttons})
        
        with open(document_path, 'rb') as document:
            bot.send_document(
                chat_id=telegram_id,
                document=document,
                caption=caption,
                parse_mode='HTML',
                reply_markup=reply_markup
            )
        
        return True
        
    except Exception as e:
        logger.error(f"Error sending document message to {telegram_id}: {e}")
        return False

def edit_message_text(telegram_id: int, message_id: int, new_text: str,
                     buttons: Optional[list] = None) -> bool:
    """Edit existing message text"""
    try:
        reply_markup = None
        
        if buttons:
            reply_markup = _build_inline_keyboard({'buttons': buttons})
        
        bot.edit_message_text(
            chat_id=telegram_id,
            message_id=message_id,
            text=new_text,
            parse_mode='HTML',
            reply_markup=reply_markup,
            disable_web_page_preview=True
        )
        
        return True
        
    except Exception as e:
        logger.error(f"Error editing message {message_id} for user {telegram_id}: {e}")
        return False

def delete_message(telegram_id: int, message_id: int) -> bool:
    """Delete message"""
    try:
        bot.delete_message(chat_id=telegram_id, message_id=message_id)
        return True
        
    except Exception as e:
        logger.error(f"Error deleting message {message_id} for user {telegram_id}: {e}")
        return False

def forward_message(from_chat_id: int, to_chat_id: int, message_id: int) -> bool:
    """Forward message"""
    try:
        bot.forward_message(
            chat_id=to_chat_id,
            from_chat_id=from_chat_id,
            message_id=message_id
        )
        return True
        
    except Exception as e:
        logger.error(f"Error forwarding message {message_id}: {e}")
        return False