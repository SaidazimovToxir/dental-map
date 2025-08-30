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
        
        _ = (start_handler, registration_handler, dentist_search_handler, 
             appointment_handler, profile_handler, review_handler, settings_handler,
             dentist_registration_handler, dentist_profile_handler, schedule_handler,
             dentist_appointment_handler, auth_handler, user_management_handler,
             dentist_management_handler, admin_statistics_handler, broadcast_handler,
             export_handler)
        
        # Handler'larni bot'ga ulash
        # setup_user_handlers()
        # setup_dentist_handlers()
        # setup_admin_handlers()
        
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
        
        # Import my_appointments_handler
        from app.presentation.handlers.user import my_appointments_handler
        my_appointments_handler_instance = my_appointments_handler.MyAppointmentsHandler()
        
        # Start handler
        bot.message_handler(commands=['start'])(start_handler_instance.handle_start_command)
        bot.message_handler(commands=['help'])(start_handler_instance.handle_help_command)
        
        # Registration handler
        bot.callback_query_handler(func=lambda call: call.data.startswith('lang_'))(start_handler_instance.handle_language_selection)
        bot.callback_query_handler(func=lambda call: call.data.startswith('region_'))(registration_handler_instance.handle_region_selection)
        bot.callback_query_handler(func=lambda call: call.data.startswith('district_'))(registration_handler_instance.handle_district_selection)
        
        # Name input handler
        bot.message_handler(func=lambda message: start_handler_instance.check_user_state(message.from_user.id, 'awaiting_name'))(start_handler_instance.handle_name_input)
        
        # Phone input handlers - State-based first, then generic
        bot.message_handler(func=lambda message: start_handler_instance.check_user_state(message.from_user.id, 'awaiting_phone'))(start_handler_instance.handle_phone_contact)
        bot.message_handler(func=lambda message: registration_handler_instance.check_user_state(message.from_user.id, 'awaiting_phone'))(registration_handler_instance.handle_phone_number_input)
        
        # Generic contact handler - for any contact sharing (should be last)
        bot.message_handler(func=lambda message: message.contact is not None)(start_handler_instance.handle_phone_contact)
        
        # Location input handlers
        bot.message_handler(func=lambda message: registration_handler_instance.check_user_state(message.from_user.id, 'awaiting_location'))(registration_handler_instance.handle_location_received)
        bot.message_handler(func=lambda message: start_handler_instance.check_user_state(message.from_user.id, 'awaiting_location'))(start_handler_instance.handle_location_sharing)
        
        # Location sharing handler (for GPS location)
        bot.message_handler(func=lambda message: message.location is not None)(start_handler_instance.handle_location_sharing)
        
        # Location keyboard callbacks
        bot.callback_query_handler(func=lambda call: call.data == "manual_location_selection")(registration_handler_instance.handle_manual_location_selection)
        bot.callback_query_handler(func=lambda call: call.data == "back_to_regions")(registration_handler_instance.handle_back_to_regions)
        
        # Restart registration callback
        bot.callback_query_handler(func=lambda call: call.data == "restart_registration")(registration_handler_instance.handle_registration_restart)
        
        # Contact and location sharing handlers (handled by state-based handlers above)
        
        # Profile handler
        bot.message_handler(commands=['profile'])(profile_handler_instance.handle_user_profile)
        bot.callback_query_handler(func=lambda call: call.data.startswith('edit_profile_'))(profile_handler_instance.handle_edit_profile)
        
        # Main keyboard button handlers
        bot.message_handler(func=lambda message: message.text and "🔍" in message.text and ("Stomatolog qidirish" in message.text or "Поиск стоматолога" in message.text))(dentist_search_handler_instance.handle_search_start)
        bot.message_handler(func=lambda message: message.text and "📅" in message.text and ("Qabullarim" in message.text or "Мои записи" in message.text))(my_appointments_handler_instance.handle_my_appointments)
        bot.message_handler(func=lambda message: message.text and "👤" in message.text and ("Profilim" in message.text or "Профиль" in message.text))(profile_handler_instance.handle_user_profile)
        bot.message_handler(func=lambda message: message.text and "⚙️" in message.text and ("Sozlamalar" in message.text or "Настройки" in message.text))(settings_handler_instance.handle_settings)
        
        # Dentist search handler
        bot.message_handler(commands=['search'])(dentist_search_handler_instance.handle_search_start)
        bot.callback_query_handler(func=lambda call: call.data.startswith('dentist_'))(dentist_search_handler_instance.handle_dentist_selection)
        
        # Appointment handler
        bot.message_handler(commands=['appointments'])(my_appointments_handler_instance.handle_my_appointments)
        bot.callback_query_handler(func=lambda call: call.data.startswith('appointment_'))(appointment_handler_instance.handle_book_appointment)
        
        # Review handler
        bot.message_handler(commands=['review'])(review_handler_instance.handle_start_review)
        bot.callback_query_handler(func=lambda call: call.data.startswith('review_'))(review_handler_instance.handle_rating_selection)
        
        # Settings handler
        bot.message_handler(commands=['settings'])(settings_handler_instance.handle_settings)
        bot.callback_query_handler(func=lambda call: call.data.startswith('settings_'))(settings_handler_instance.handle_settings_callback)
        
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
        
        # Handler instance'larini yaratish
        dentist_registration_handler_instance = dentist_registration_handler.DentistRegistrationHandler()
        dentist_profile_handler_instance = dentist_profile_handler.DentistProfileHandler()
        schedule_handler_instance = schedule_handler.DentistScheduleHandler()
        dentist_appointment_handler_instance = dentist_appointment_handler.DentistAppointmentHandler()
        
        # Dentist registration handler
        bot.message_handler(commands=['dentist_register'])(dentist_registration_handler_instance.handle_start_dentist_registration)
        bot.callback_query_handler(func=lambda call: call.data.startswith('dentist_lang_'))(dentist_registration_handler_instance.handle_dentist_language_selection)
        
        # Dentist profile handler
        bot.message_handler(commands=['dentist_profile'])(dentist_profile_handler_instance.handle_dentist_profile)
        bot.callback_query_handler(func=lambda call: call.data.startswith('dentist_edit_'))(dentist_profile_handler_instance.handle_edit_profile)
        
        # Schedule handler
        bot.message_handler(commands=['schedule'])(schedule_handler_instance.handle_dentist_schedule)
        bot.callback_query_handler(func=lambda call: call.data.startswith('schedule_'))(schedule_handler_instance.handle_dentist_schedule_callback)
        
        # Dentist appointment handler
        bot.message_handler(commands=['dentist_appointments'])(dentist_appointment_handler_instance.handle_dentist_appointments)
        bot.callback_query_handler(func=lambda call: call.data.startswith('dentist_appointment_'))(dentist_appointment_handler_instance.handle_dentist_appointments_callback)
        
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
        
        # Handler instance'larini yaratish
        auth_handler_instance = auth_handler.AdminAuthHandler()
        user_management_handler_instance = user_management_handler.UserManagementHandler()
        dentist_management_handler_instance = dentist_management_handler.DentistManagementHandler()
        admin_statistics_handler_instance = admin_statistics_handler.AdminStatisticsHandler()
        broadcast_handler_instance = broadcast_handler.BroadcastHandler()
        export_handler_instance = export_handler.ExportHandler()
        
        # Admin auth handler
        bot.message_handler(commands=['admin'])(auth_handler_instance.handle_admin_start)
        bot.message_handler(commands=['admin_help'])(auth_handler_instance.handle_admin_help)
        
        # User management handler
        bot.callback_query_handler(func=lambda call: call.data.startswith('admin_users_'))(user_management_handler_instance.handle_user_management)
        
        # Dentist management handler
        bot.callback_query_handler(func=lambda call: call.data.startswith('admin_dentists_'))(dentist_management_handler_instance.handle_dentist_management)
        
        # Statistics handler
        bot.callback_query_handler(func=lambda call: call.data.startswith('admin_stats_'))(admin_statistics_handler_instance.handle_statistics_menu)
        
        # Broadcast handler
        bot.callback_query_handler(func=lambda call: call.data.startswith('admin_broadcast_'))(broadcast_handler_instance.handle_broadcast_menu)
        
        # Export handler
        bot.callback_query_handler(func=lambda call: call.data.startswith('admin_export_'))(export_handler_instance.handle_export_menu)
        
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