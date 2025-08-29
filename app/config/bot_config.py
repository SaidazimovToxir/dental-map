"""
Telegram Bot konfiguratsiyasi
"""
import telebot
from telebot.storage import StateMemoryStorage
from telebot import logger as telebot_logger
import logging

from app.config.settings import settings

# Bot logger sozlash
telebot_logger.setLevel(logging.INFO)

# Bot instance yaratish
bot = telebot.TeleBot(
    token=settings.telegram.bot_token,
    state_storage=StateMemoryStorage(),
    threaded=True,
    skip_pending=True,
    parse_mode='HTML'  # Default parse mode
)

# Bot logger
logger = logging.getLogger(__name__)


def setup_bot_logging():
    """Bot uchun logging sozlash"""
    if settings.debug:
        telebot_logger.setLevel(logging.DEBUG)
    else:
        telebot_logger.setLevel(logging.WARNING)


def get_bot_info():
    """Bot ma'lumotlarini olish"""
    try:
        bot_info = bot.get_me()
        logger.info(f"Bot started: @{bot_info.username} ({bot_info.first_name})")
        return bot_info
    except Exception as e:
        logger.error(f"Failed to get bot info: {e}")
        return None


def set_bot_commands():
    """Bot kommandalari ro'yxatini sozlash"""
    commands = [
        telebot.types.BotCommand("start", "Botni ishga tushirish"),
        telebot.types.BotCommand("help", "Yordam"),
        telebot.types.BotCommand("profile", "Mening profilim"),
        telebot.types.BotCommand("appointments", "Mening qabullarim"),
        telebot.types.BotCommand("settings", "Sozlamalar"),
        telebot.types.BotCommand("cancel", "Jarayonni bekor qilish"),
    ]
    
    try:
        bot.set_my_commands(commands)
        logger.info("Bot commands set successfully")
    except Exception as e:
        logger.error(f"Failed to set bot commands: {e}")


def send_to_monitoring_group(message: str, parse_mode: str = 'HTML'):
    """Monitoring gruppaga xabar yuborish"""
    try:
        bot.send_message(
            chat_id=settings.telegram.monitoring_group_id,
            text=message,
            parse_mode=parse_mode
        )
        logger.debug(f"Message sent to monitoring group: {message[:50]}...")
    except Exception as e:
        logger.error(f"Failed to send message to monitoring group: {e}")


def notify_bot_started():
    """Bot ishga tushgani haqida xabar"""
    message = (
        "🤖 <b>Dental Map Bot Started</b>\n\n"
        f"🌍 Environment: {settings.environment}\n"
        f"📊 Debug Mode: {settings.debug}\n"
        f"🕐 Time: {settings.timezone}"
    )
    send_to_monitoring_group(message)


def notify_bot_stopped():
    """Bot to'xtagani haqida xabar"""
    message = "🔴 <b>Dental Map Bot Stopped</b>"
    send_to_monitoring_group(message)


def notify_error(error_message: str, user_id: int = None):
    """Xato haqida monitoring gruppaga xabar"""
    message = (
        "❌ <b>Bot Error</b>\n\n"
        f"💬 Error: <code>{error_message}</code>\n"
    )
    
    if user_id:
        message += f"👤 User ID: <code>{user_id}</code>\n"
    
    send_to_monitoring_group(message)


def notify_new_user(user_id: int, username: str = None, phone: str = None):
    """Yangi user haqida xabar"""
    message = (
        "👤 <b>New User Registered</b>\n\n"
        f"🆔 ID: <code>{user_id}</code>\n"
    )
    
    if username:
        message += f"📝 Username: @{username}\n"
    if phone:
        message += f"📞 Phone: <code>{phone}</code>\n"
    
    send_to_monitoring_group(message)


def notify_new_dentist_request(dentist_name: str, clinic_name: str):
    """Yangi stomatolog so'rovi haqida xabar"""
    message = (
        "🦷 <b>New Dentist Registration Request</b>\n\n"
        f"👨‍⚕️ Name: {dentist_name}\n"
        f"🏥 Clinic: {clinic_name}\n"
        f"⏰ Waiting for admin approval"
    )
    send_to_monitoring_group(message)


def notify_payment_success(amount: float, dentist_name: str, payment_method: str):
    """Muvaffaqiyatli to'lov haqida xabar"""
    message = (
        "💰 <b>Payment Successful</b>\n\n"
        f"👨‍⚕️ Dentist: {dentist_name}\n"
        f"💵 Amount: {amount:,.0f} UZS\n"
        f"💳 Method: {payment_method}"
    )
    send_to_monitoring_group(message)


def notify_payment_failed(amount: float, dentist_name: str, error: str):
    """To'lov xatosi haqida xabar"""
    message = (
        "❌ <b>Payment Failed</b>\n\n"
        f"👨‍⚕️ Dentist: {dentist_name}\n"
        f"💵 Amount: {amount:,.0f} UZS\n"
        f"💬 Error: <code>{error}</code>"
    )
    send_to_monitoring_group(message)


def notify_daily_stats(users_count: int, dentists_count: int, appointments_count: int):
    """Kunlik statistika"""
    message = (
        "📊 <b>Daily Statistics</b>\n\n"
        f"👥 Total Users: {users_count}\n"
        f"🦷 Active Dentists: {dentists_count}\n"
        f"📅 Today's Appointments: {appointments_count}"
    )
    send_to_monitoring_group(message)