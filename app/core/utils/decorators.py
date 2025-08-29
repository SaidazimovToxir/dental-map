import functools
import time
import asyncio
from typing import Any, Callable, Dict, Optional
from datetime import datetime, timedelta

from app.core.utils.logger import get_logger
from app.infrastructure.cache.cache_service import cache_service
from app.core.utils.exceptions import RateLimitExceededException, AccessDeniedException

logger = get_logger(__name__)


def rate_limit(max_calls: int = 10, window_seconds: int = 60):
    """
    Rate limiting decorator
    
    Args:
        max_calls: Maximum number of calls allowed
        window_seconds: Time window in seconds
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Get identifier (usually user_id or telegram_id)
            identifier = None
            
            # Try to get identifier from different argument positions
            if args and hasattr(args[0], 'telegram_id'):
                identifier = args[0].telegram_id
            elif args and isinstance(args[0], int):
                identifier = args[0]
            elif 'user_id' in kwargs:
                identifier = kwargs['user_id']
            elif 'telegram_id' in kwargs:
                identifier = kwargs['telegram_id']
            
            if identifier:
                rate_key = f"rate_limit:{func.__name__}:{identifier}"
                
                if not cache_service.check_rate_limit(rate_key, max_calls, window_seconds):
                    remaining = cache_service.get_rate_limit_remaining(rate_key, max_calls)
                    raise RateLimitExceededException(
                        f"Rate limit exceeded for {func.__name__}. Remaining: {remaining}"
                    )
            
            return func(*args, **kwargs)
        return wrapper
    return decorator


def retry(max_attempts: int = 3, delay: float = 1.0, backoff: float = 2.0, exceptions: tuple = (Exception,)):
    """
    Retry decorator with exponential backoff
    
    Args:
        max_attempts: Maximum number of retry attempts
        delay: Initial delay between attempts
        backoff: Backoff multiplier
        exceptions: Tuple of exceptions to catch and retry
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            current_delay = delay
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    
                    if attempt == max_attempts - 1:
                        logger.error(f"Function {func.__name__} failed after {max_attempts} attempts: {e}")
                        raise e
                    
                    logger.warning(f"Function {func.__name__} failed on attempt {attempt + 1}/{max_attempts}: {e}")
                    time.sleep(current_delay)
                    current_delay *= backoff
            
            if last_exception:
                raise last_exception
                
        return wrapper
    return decorator


def cache_result(expire_seconds: int = 300, key_prefix: str = None):
    """
    Cache function result decorator
    
    Args:
        expire_seconds: Cache expiration time in seconds
        key_prefix: Custom cache key prefix
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key
            func_name = func.__name__
            if key_prefix:
                cache_key = f"{key_prefix}:{func_name}"
            else:
                cache_key = f"cache:{func_name}"
            
            # Add arguments to key if they are simple types
            try:
                simple_args = [str(arg) for arg in args if isinstance(arg, (str, int, float, bool))]
                simple_kwargs = [f"{k}:{v}" for k, v in kwargs.items() if isinstance(v, (str, int, float, bool))]
                
                if simple_args:
                    cache_key += ":" + ":".join(simple_args)
                if simple_kwargs:
                    cache_key += ":" + ":".join(simple_kwargs)
            except:
                pass
            
            # Try to get from cache
            cached_result = cache_service.get(cache_key)
            if cached_result is not None:
                logger.debug(f"Cache hit for {func_name}")
                return cached_result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            if result is not None:
                cache_service.set(cache_key, result, expire_seconds)
                logger.debug(f"Cached result for {func_name}")
            
            return result
        return wrapper
    return decorator


def log_execution_time(include_args: bool = False):
    """
    Log function execution time
    
    Args:
        include_args: Whether to include function arguments in log
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            func_name = func.__name__
            
            try:
                result = func(*args, **kwargs)
                execution_time = time.time() - start_time
                
                log_msg = f"Function {func_name} executed in {execution_time:.3f}s"
                if include_args and args:
                    log_msg += f" with args: {args[:3]}..." if len(args) > 3 else f" with args: {args}"
                
                logger.debug(log_msg)
                return result
                
            except Exception as e:
                execution_time = time.time() - start_time
                logger.error(f"Function {func_name} failed after {execution_time:.3f}s: {e}")
                raise
                
        return wrapper
    return decorator


def require_admin_permission(permission: str):
    """
    Require admin permission decorator
    
    Args:
        permission: Required permission name
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Extract telegram_id from arguments
            telegram_id = None
            
            if args and hasattr(args[0], 'telegram_id'):
                telegram_id = args[0].telegram_id
            elif 'telegram_id' in kwargs:
                telegram_id = kwargs['telegram_id']
            elif len(args) > 1 and isinstance(args[1], int):
                telegram_id = args[1]
            
            if not telegram_id:
                raise AccessDeniedException("Admin telegram_id not found")
            
            # Check admin permission
            from app.config.database import get_db_session
            from app.core.services.admin_service import AdminService
            
            with get_db_session() as db:
                admin_service = AdminService(db)
                if not admin_service.has_permission(telegram_id, permission):
                    raise AccessDeniedException(f"Permission '{permission}' required")
            
            return func(*args, **kwargs)
        return wrapper
    return decorator


def require_super_admin():
    """
    Require super admin role decorator
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Extract telegram_id from arguments
            telegram_id = None
            
            if args and hasattr(args[0], 'telegram_id'):
                telegram_id = args[0].telegram_id
            elif 'telegram_id' in kwargs:
                telegram_id = kwargs['telegram_id']
            elif len(args) > 1 and isinstance(args[1], int):
                telegram_id = args[1]
            
            if not telegram_id:
                raise AccessDeniedException("Admin telegram_id not found")
            
            # Check super admin role
            from app.config.database import get_db_session
            from app.core.services.admin_service import AdminService
            
            with get_db_session() as db:
                admin_service = AdminService(db)
                if not admin_service.is_super_admin(telegram_id):
                    raise AccessDeniedException("Super Admin role required")
            
            return func(*args, **kwargs)
        return wrapper
    return decorator


def validate_input(**validators):
    """
    Input validation decorator
    
    Usage:
        @validate_input(telegram_id=int, name=str)
        def my_function(telegram_id, name):
            pass
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Get function signature
            import inspect
            sig = inspect.signature(func)
            bound_args = sig.bind(*args, **kwargs)
            bound_args.apply_defaults()
            
            # Validate arguments
            for param_name, expected_type in validators.items():
                if param_name in bound_args.arguments:
                    value = bound_args.arguments[param_name]
                    if value is not None and not isinstance(value, expected_type):
                        raise ValueError(f"Parameter '{param_name}' must be of type {expected_type.__name__}")
            
            return func(*args, **kwargs)
        return wrapper
    return decorator


def handle_database_errors(default_return: Any = None):
    """
    Database error handling decorator
    
    Args:
        default_return: Default value to return on database error
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                from sqlalchemy.exc import SQLAlchemyError
                
                if isinstance(e, SQLAlchemyError):
                    logger.error(f"Database error in {func.__name__}: {e}")
                    
                    # Try to rollback transaction
                    try:
                        if args and hasattr(args[0], 'db'):
                            args[0].db.rollback()
                    except:
                        pass
                    
                    return default_return
                else:
                    raise e
        return wrapper
    return decorator


def async_to_sync(func: Callable) -> Callable:
    """
    Convert async function to sync
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        loop = None
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            pass
        
        if loop is None:
            return asyncio.run(func(*args, **kwargs))
        else:
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(asyncio.run, func(*args, **kwargs))
                return future.result()
    
    return wrapper


def singleton(cls):
    """
    Singleton decorator for classes
    """
    instances = {}
    
    @functools.wraps(cls)
    def get_instance(*args, **kwargs):
        if cls not in instances:
            instances[cls] = cls(*args, **kwargs)
        return instances[cls]
    
    return get_instance


def deprecated(message: str = None):
    """
    Mark function as deprecated
    
    Args:
        message: Optional deprecation message
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            import warnings
            
            warning_msg = f"Function '{func.__name__}' is deprecated."
            if message:
                warning_msg += f" {message}"
            
            warnings.warn(warning_msg, DeprecationWarning, stacklevel=2)
            logger.warning(warning_msg)
            
            return func(*args, **kwargs)
        return wrapper
    return decorator


def measure_memory():
    """
    Measure memory usage of function
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                import psutil
                import os
                
                process = psutil.Process(os.getpid())
                mem_before = process.memory_info().rss / 1024 / 1024  # MB
                
                result = func(*args, **kwargs)
                
                mem_after = process.memory_info().rss / 1024 / 1024  # MB
                mem_diff = mem_after - mem_before
                
                logger.debug(f"Function {func.__name__} memory usage: {mem_diff:.2f} MB")
                
                return result
                
            except ImportError:
                logger.warning("psutil not available for memory monitoring")
                return func(*args, **kwargs)
                
        return wrapper
    return decorator