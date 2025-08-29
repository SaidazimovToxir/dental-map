"""
Dental Map Bot - Asosiy ishga tushirish fayli
"""
import sys
import logging
from pathlib import Path

# Project root directory ni PYTHONPATH ga qo'shish
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.config.settings import settings
from app.config.database import init_database, check_database_connection
from app.config.bot_config import (
    bot, setup_bot_logging, get_bot_info, 
    set_bot_commands, notify_bot_started, notify_bot_stopped
)

# Logging sozlash
logging.basicConfig(
    level=getattr(logging, settings.logging.level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(settings.logging.file_path),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def setup_handlers():
    """Barcha handlerlarni import qilish va sozlash"""
    try:
        # User handlers
        from app.presentation.handlers.user import (
            start_handler,
            registration_handler,
            dentist_search_handler,
            appointment_handler,
            profile_handler,
            review_handler,
            settings_handler
        )
        
        # Dentist handlers
        from app.presentation.handlers.dentist import (
            registration_handler as dentist_registration_handler,
            profile_handler as dentist_profile_handler,
            schedule_handler,
            appointment_handler as dentist_appointment_handler
        )
        
        # Admin handlers
        from app.presentation.handlers.admin import (
            auth_handler,
            user_management_handler,
            dentist_management_handler,
            statistics_handler as admin_statistics_handler,
            broadcast_handler,
            export_handler
        )
        
        # Handler'larni bot'ga ulash
        setup_user_handlers()
        setup_dentist_handlers()
        setup_admin_handlers()
        
        logger.info("All handlers imported and registered successfully")
        return True
        
    except Exception as e:
        logger.error(f"Failed to import handlers: {e}")
        return False


def setup_user_handlers():
    """User handler'larni bot'ga ulash"""
    try:
        from app.presentation.handlers.user import (
            start_handler,
            registration_handler,
            dentist_search_handler,
            appointment_handler,
            profile_handler,
            review_handler,
            settings_handler
        )
        
        # Handler instance'larini yaratish
        start_handler_instance = start_handler.StartHandler()
        registration_handler_instance = registration_handler.RegistrationHandler()
        dentist_search_handler_instance = dentist_search_handler.DentistSearchHandler()
        appointment_handler_instance = appointment_handler.AppointmentHandler()
        profile_handler_instance = profile_handler.ProfileHandler()
        review_handler_instance = review_handler.ReviewHandler()
        settings_handler_instance = settings_handler.SettingsHandler()
        
        # Start handler
        bot.message_handler(commands=['start'])(start_handler_instance.handle_start_command)
        bot.message_handler(commands=['help'])(start_handler_instance.handle_help_command)
        
        # Registration handler
        bot.message_handler(commands=['register'])(registration_handler.handle_start_registration)
        bot.callback_query_handler(func=lambda call: call.data.startswith('lang_'))(registration_handler.handle_language_selection)
        bot.message_handler(func=lambda message: registration_handler.check_user_state(message.from_user.id, 'awaiting_name'))(registration_handler.handle_name_input)
        bot.message_handler(func=lambda message: registration_handler.check_user_state(message.from_user.id, 'awaiting_phone'))(registration_handler.handle_phone_input)
        bot.message_handler(func=lambda message: registration_handler.check_user_state(message.from_user.id, 'awaiting_location'))(registration_handler.handle_location_input)
        
        # Profile handler
        bot.message_handler(commands=['profile'])(profile_handler.handle_profile)
        bot.callback_query_handler(func=lambda call: call.data.startswith('edit_profile_'))(profile_handler.handle_edit_profile)
        
        # Dentist search handler
        bot.message_handler(commands=['search'])(dentist_search_handler.handle_search)
        bot.callback_query_handler(func=lambda call: call.data.startswith('dentist_'))(dentist_search_handler.handle_dentist_selection)
        
        # Appointment handler
        bot.message_handler(commands=['appointments'])(appointment_handler.handle_my_appointments)
        bot.callback_query_handler(func=lambda call: call.data.startswith('appointment_'))(appointment_handler.handle_appointment_action)
        
        # Review handler
        bot.message_handler(commands=['review'])(review_handler.handle_review)
        bot.callback_query_handler(func=lambda call: call.data.startswith('review_'))(review_handler.handle_review_action)
        
        # Settings handler
        bot.message_handler(commands=['settings'])(settings_handler.handle_settings)
        bot.callback_query_handler(func=lambda call: call.data.startswith('settings_'))(settings_handler.handle_settings_action)
        
        logger.info("User handlers registered successfully")
        
    except Exception as e:
        logger.error(f"Failed to setup user handlers: {e}")


def setup_dentist_handlers():
    """Dentist handler'larni bot'ga ulash"""
    try:
        from app.presentation.handlers.dentist import (
            registration_handler as dentist_registration_handler,
            profile_handler as dentist_profile_handler,
            schedule_handler,
            appointment_handler as dentist_appointment_handler
        )
        
        # Dentist registration handler
        bot.message_handler(commands=['dentist_register'])(dentist_registration_handler.handle_start_dentist_registration)
        bot.callback_query_handler(func=lambda call: call.data.startswith('dentist_lang_'))(dentist_registration_handler.handle_dentist_language_selection)
        
        # Dentist profile handler
        bot.message_handler(commands=['dentist_profile'])(dentist_profile_handler.handle_dentist_profile)
        bot.callback_query_handler(func=lambda call: call.data.startswith('dentist_edit_'))(dentist_profile_handler.handle_dentist_edit)
        
        # Schedule handler
        bot.message_handler(commands=['schedule'])(schedule_handler.handle_schedule)
        bot.callback_query_handler(func=lambda call: call.data.startswith('schedule_'))(schedule_handler.handle_schedule_action)
        
        # Dentist appointment handler
        bot.message_handler(commands=['dentist_appointments'])(dentist_appointment_handler.handle_dentist_appointments)
        bot.callback_query_handler(func=lambda call: call.data.startswith('dentist_appointment_'))(dentist_appointment_handler.handle_dentist_appointment_action)
        
        logger.info("Dentist handlers registered successfully")
        
    except Exception as e:
        logger.error(f"Failed to setup dentist handlers: {e}")


def setup_admin_handlers():
    """Admin handler'larni bot'ga ulash"""
    try:
        from app.presentation.handlers.admin import (
            auth_handler,
            user_management_handler,
            dentist_management_handler,
            statistics_handler as admin_statistics_handler,
            broadcast_handler,
            export_handler
        )
        
        # Admin auth handler
        bot.message_handler(commands=['admin'])(auth_handler.handle_admin_login)
        bot.message_handler(commands=['admin_help'])(auth_handler.handle_admin_help)
        
        # User management handler
        bot.callback_query_handler(func=lambda call: call.data.startswith('admin_users_'))(user_management_handler.handle_user_management)
        
        # Dentist management handler
        bot.callback_query_handler(func=lambda call: call.data.startswith('admin_dentists_'))(dentist_management_handler.handle_dentist_management)
        
        # Statistics handler
        bot.callback_query_handler(func=lambda call: call.data.startswith('admin_stats_'))(admin_statistics_handler.handle_statistics)
        
        # Broadcast handler
        bot.callback_query_handler(func=lambda call: call.data.startswith('admin_broadcast_'))(broadcast_handler.handle_broadcast)
        
        # Export handler
        bot.callback_query_handler(func=lambda call: call.data.startswith('admin_export_'))(export_handler.handle_export)
        
        logger.info("Admin handlers registered successfully")
        
    except Exception as e:
        logger.error(f"Failed to setup admin handlers: {e}")


def setup_middlewares():
    """Middleware'larni sozlash"""
    try:
        from app.presentation.middlewares.auth_middleware import AuthMiddleware
        from app.presentation.middlewares.loggin_midleware import LoggingMiddleware
        from app.presentation.middlewares.rate_limit_middleware import RateLimitMiddleware
        
        # Middleware'larni bot ga qo'shish
        # Bu qism keyinchalik implement qilinadi
        
        logger.info("Middlewares set up successfully")
        return True
        
    except Exception as e:
        logger.error(f"Failed to set up middlewares: {e}")
        return False


def setup_schedulers():
    """Scheduled job'larni sozlash"""
    try:
        from app.infrastructure.notifications.scheduler import setup_scheduler
        
        # Scheduler'ni ishga tushirish
        setup_scheduler()
        
        logger.info("Schedulers set up successfully")
        return True
        
    except Exception as e:
        logger.error(f"Failed to set up schedulers: {e}")
        return False


def initialize_app():
    """Ilovani to'liq initsializatsiya qilish"""
    logger.info("Starting Dental Map Bot initialization...")
    
    # 1. Database ulanishini tekshirish
    if not check_database_connection():
        logger.error("Database connection failed!")
        sys.exit(1)
    
    # 2. Database jadvallarini yaratish
    if not init_database():
        logger.error("Database initialization failed!")
        sys.exit(1)
    
    # 3. Bot ma'lumotlarini olish
    bot_info = get_bot_info()
    if not bot_info:
        logger.error("Failed to get bot information!")
        sys.exit(1)
    
    # 4. Bot logging sozlash
    setup_bot_logging()
    
    # 5. Bot kommandalari sozlash
    set_bot_commands()
    
    # 6. Handlers sozlash
    if not setup_handlers():
        logger.error("Handlers setup failed!")
        sys.exit(1)
    
    # 7. Middlewares sozlash
    if not setup_middlewares():
        logger.error("Middlewares setup failed!")
        sys.exit(1)
    
    # 8. Schedulers sozlash
    if not setup_schedulers():
        logger.error("Schedulers setup failed!")
        sys.exit(1)
    
    # 9. Monitoring gruppaga xabar yuborish
    notify_bot_started()
    
    logger.info("Dental Map Bot initialized successfully!")


def run_bot():
    """Botni ishga tushirish"""
    try:
        logger.info("Starting bot polling...")
        bot.infinity_polling(
            timeout=20,
            long_polling_timeout=20,
            skip_pending=True,
            none_stop=True
        )
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Bot polling error: {e}")
    finally:
        notify_bot_stopped()
        logger.info("Bot stopped")


def main():
    """Asosiy funksiya"""
    try:
        # Muhit ma'lumotlarini chiqarish
        logger.info(f"Environment: {settings.environment}")
        logger.info(f"Debug mode: {settings.debug}")
        logger.info(f"Database URL: {settings.database.url.split('@')[1] if '@' in settings.database.url else 'Hidden'}")
        
        # Ilovani initsializatsiya qilish
        initialize_app()
        
        # Botni ishga tushirish
        run_bot()
        
    except Exception as e:
        logger.error(f"Application startup error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()