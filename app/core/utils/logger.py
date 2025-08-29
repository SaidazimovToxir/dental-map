import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler
from datetime import datetime
from typing import Optional
from app.config.settings import settings

class CustomFormatter(logging.Formatter):
    """Custom formatter with colors for console output"""
    
    COLORS = {
        'DEBUG': '\033[36m',    # Cyan
        'INFO': '\033[32m',     # Green
        'WARNING': '\033[33m',  # Yellow
        'ERROR': '\033[31m',    # Red
        'CRITICAL': '\033[35m', # Magenta
        'RESET': '\033[0m'      # Reset
    }

    def format(self, record):
        log_color = self.COLORS.get(record.levelname, self.COLORS['RESET'])
        reset_color = self.COLORS['RESET']
        
        # Add color to levelname
        record.levelname = f"{log_color}{record.levelname}{reset_color}"
        
        return super().format(record)

def setup_logger(name: str = "dental_map_bot", 
                log_level: str = None,
                log_file: str = None,
                max_file_size: int = None,
                backup_count: int = None) -> logging.Logger:
    """Setup logger with file and console handlers"""
    
    # Use settings if parameters not provided
    log_level = log_level or settings.logging.level
    log_file = log_file or settings.logging.file_path
    max_file_size = max_file_size or settings.logging.max_size
    backup_count = backup_count or settings.logging.backup_count
    
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Create logs directory
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # File handler with rotation
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=max_file_size,
        backupCount=backup_count,
        encoding='utf-8'
    )
    
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    file_handler.setFormatter(file_formatter)
    
    # Console handler with colors
    console_handler = logging.StreamHandler(sys.stdout)
    console_formatter = CustomFormatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    
    # Add handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

def get_logger(name: str = None) -> logging.Logger:
    """Get logger instance"""
    if name is None:
        name = "dental_map_bot"
    
    return logging.getLogger(name)

class BotLogger:
    """Bot-specific logger with additional context"""
    
    def __init__(self, name: str = "bot"):
        self.logger = get_logger(name)
    
    def log_user_action(self, user_id: int, action: str, details: str = None):
        """Log user action"""
        message = f"User {user_id} - {action}"
        if details:
            message += f" - {details}"
        self.logger.info(message)
    
    def log_dentist_action(self, dentist_id: int, action: str, details: str = None):
        """Log dentist action"""
        message = f"Dentist {dentist_id} - {action}"
        if details:
            message += f" - {details}"
        self.logger.info(message)
    
    def log_admin_action(self, admin_id: int, action: str, target: str = None, details: str = None):
        """Log admin action"""
        message = f"Admin {admin_id} - {action}"
        if target:
            message += f" - Target: {target}"
        if details:
            message += f" - {details}"
        self.logger.info(message)
    
    def log_appointment(self, appointment_id: int, action: str, user_id: int = None, dentist_id: int = None):
        """Log appointment-related action"""
        message = f"Appointment {appointment_id} - {action}"
        if user_id:
            message += f" - User: {user_id}"
        if dentist_id:
            message += f" - Dentist: {dentist_id}"
        self.logger.info(message)
    
    def log_payment(self, payment_id: int, action: str, dentist_id: int = None, amount: float = None):
        """Log payment-related action"""
        message = f"Payment {payment_id} - {action}"
        if dentist_id:
            message += f" - Dentist: {dentist_id}"
        if amount:
            message += f" - Amount: {amount}"
        self.logger.info(message)
    
    def log_error(self, error: Exception, context: str = None, user_id: int = None):
        """Log error with context"""
        message = f"Error: {str(error)}"
        if context:
            message += f" - Context: {context}"
        if user_id:
            message += f" - User: {user_id}"
        self.logger.error(message, exc_info=True)
    
    def log_api_call(self, endpoint: str, method: str, status_code: int, response_time: float = None):
        """Log API call"""
        message = f"API Call: {method} {endpoint} - Status: {status_code}"
        if response_time:
            message += f" - Time: {response_time:.3f}s"
        self.logger.info(message)
    
    def log_notification(self, notification_id: int, action: str, target_type: str = None, target_id: int = None):
        """Log notification action"""
        message = f"Notification {notification_id} - {action}"
        if target_type and target_id:
            message += f" - Target: {target_type} {target_id}"
        self.logger.info(message)

# Global logger instances
main_logger = setup_logger("dental_map_bot")
bot_logger = BotLogger("bot")
db_logger = get_logger("database")
api_logger = get_logger("api")
scheduler_logger = get_logger("scheduler")

def log_function_call(func):
    """Decorator to log function calls"""
    def wrapper(*args, **kwargs):
        logger = get_logger(func.__module__)
        logger.debug(f"Calling function: {func.__name__}")
        try:
            result = func(*args, **kwargs)
            logger.debug(f"Function {func.__name__} completed successfully")
            return result
        except Exception as e:
            logger.error(f"Function {func.__name__} failed: {str(e)}", exc_info=True)
            raise
    return wrapper

def log_execution_time(func):
    """Decorator to log function execution time"""
    def wrapper(*args, **kwargs):
        logger = get_logger(func.__module__)
        start_time = datetime.now()
        
        try:
            result = func(*args, **kwargs)
            execution_time = (datetime.now() - start_time).total_seconds()
            logger.debug(f"Function {func.__name__} executed in {execution_time:.3f}s")
            return result
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"Function {func.__name__} failed after {execution_time:.3f}s: {str(e)}")
            raise
    return wrapper