from typing import Any, Optional, Dict, List, Callable
from datetime import datetime, timedelta
from .redis_client import redis_client
from app.core.utils.constants import CacheKeys, TimeConstants
from app.core.utils.logger import get_logger

logger = get_logger(__name__)

class CacheService:
    def __init__(self):
        self.redis = redis_client

    # User cache methods
    def get_user_state(self, user_id: int) -> Optional[str]:
        key = CacheKeys.USER_STATE.format(user_id)
        return self.redis.get(key)

    def set_user_state(self, user_id: int, state: str, expire: int = TimeConstants.HOUR) -> bool:
        key = CacheKeys.USER_STATE.format(user_id)
        return self.redis.set(key, state, expire)

    def clear_user_state(self, user_id: int) -> bool:
        key = CacheKeys.USER_STATE.format(user_id)
        return self.redis.delete(key)

    def get_user_data(self, user_id: int) -> Dict[str, Any]:
        key = CacheKeys.USER_DATA.format(user_id)
        return self.redis.hgetall(key)

    def set_user_data(self, user_id: int, data: Dict[str, Any], expire: int = TimeConstants.HOUR) -> bool:
        key = CacheKeys.USER_DATA.format(user_id)
        result = self.redis.hset(key, data)
        if result:
            self.redis.expire(key, expire)
        return result

    def update_user_data(self, user_id: int, field: str, value: Any) -> bool:
        key = CacheKeys.USER_DATA.format(user_id)
        return self.redis.hset(key, {field: value})

    def get_user_data_field(self, user_id: int, field: str, default: Any = None) -> Any:
        key = CacheKeys.USER_DATA.format(user_id)
        return self.redis.hget(key, field, default)

    def clear_user_data(self, user_id: int) -> bool:
        key = CacheKeys.USER_DATA.format(user_id)
        return self.redis.delete(key)

    # Dentist cache methods
    def get_dentist_data(self, dentist_id: int) -> Dict[str, Any]:
        key = CacheKeys.DENTIST_DATA.format(dentist_id)
        return self.redis.hgetall(key)

    def set_dentist_data(self, dentist_id: int, data: Dict[str, Any], expire: int = TimeConstants.HOUR) -> bool:
        key = CacheKeys.DENTIST_DATA.format(dentist_id)
        result = self.redis.hset(key, data)
        if result:
            self.redis.expire(key, expire)
        return result

    def clear_dentist_data(self, dentist_id: int) -> bool:
        key = CacheKeys.DENTIST_DATA.format(dentist_id)
        return self.redis.delete(key)

    # Search results cache
    def get_search_results(self, search_hash: str) -> Optional[List[Dict]]:
        key = CacheKeys.SEARCH_RESULTS.format(search_hash)
        return self.redis.get(key)

    def set_search_results(self, search_hash: str, results: List[Dict], 
                          expire: int = TimeConstants.CACHE_MEDIUM) -> bool:
        key = CacheKeys.SEARCH_RESULTS.format(search_hash)
        return self.redis.set(key, results, expire)

    # Appointment data cache
    def get_appointment_data(self, appointment_id: int) -> Dict[str, Any]:
        key = CacheKeys.APPOINTMENT_DATA.format(appointment_id)
        return self.redis.hgetall(key)

    def set_appointment_data(self, appointment_id: int, data: Dict[str, Any], 
                           expire: int = TimeConstants.HOUR) -> bool:
        key = CacheKeys.APPOINTMENT_DATA.format(appointment_id)
        result = self.redis.hset(key, data)
        if result:
            self.redis.expire(key, expire)
        return result

    def clear_appointment_data(self, appointment_id: int) -> bool:
        key = CacheKeys.APPOINTMENT_DATA.format(appointment_id)
        return self.redis.delete(key)

    # Admin session cache
    def get_admin_session(self, admin_id: int) -> Dict[str, Any]:
        key = CacheKeys.ADMIN_SESSION.format(admin_id)
        return self.redis.hgetall(key)

    def set_admin_session(self, admin_id: int, session_data: Dict[str, Any], 
                         expire: int = TimeConstants.DAY) -> bool:
        key = CacheKeys.ADMIN_SESSION.format(admin_id)
        result = self.redis.hset(key, session_data)
        if result:
            self.redis.expire(key, expire)
        return result

    def clear_admin_session(self, admin_id: int) -> bool:
        key = CacheKeys.ADMIN_SESSION.format(admin_id)
        return self.redis.delete(key)

    # Statistics cache
    def get_statistics(self, stats_key: str) -> Optional[Dict[str, Any]]:
        key = CacheKeys.STATISTICS.format(stats_key)
        return self.redis.get(key)

    def set_statistics(self, stats_key: str, stats_data: Dict[str, Any], 
                      expire: int = TimeConstants.CACHE_LONG) -> bool:
        key = CacheKeys.STATISTICS.format(stats_key)
        return self.redis.set(key, stats_data, expire)

    # Rate limiting
    def check_rate_limit(self, identifier: str, limit: int, window: int) -> bool:
        """Check if rate limit is exceeded"""
        key = f"rate_limit:{identifier}"
        current = self.redis.incr(key)
        
        if current == 1:
            self.redis.expire(key, window)
        
        return current <= limit

    def get_rate_limit_remaining(self, identifier: str, limit: int) -> int:
        """Get remaining requests in current window"""
        key = f"rate_limit:{identifier}"
        current = self.redis.get(key, 0)
        return max(0, limit - int(current))

    # Session management
    def create_session(self, session_id: str, user_data: Dict[str, Any], 
                      expire: int = TimeConstants.DAY) -> bool:
        """Create user session"""
        key = f"session:{session_id}"
        return self.redis.set(key, user_data, expire)

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session data"""
        key = f"session:{session_id}"
        return self.redis.get(key)

    def update_session(self, session_id: str, data: Dict[str, Any]) -> bool:
        """Update session data"""
        key = f"session:{session_id}"
        current_data = self.get_session(session_id)
        if current_data:
            current_data.update(data)
            return self.redis.set(key, current_data)
        return False

    def delete_session(self, session_id: str) -> bool:
        """Delete session"""
        key = f"session:{session_id}"
        return self.redis.delete(key)

    # Temporary data storage
    def store_temp_data(self, temp_id: str, data: Any, expire: int = TimeConstants.HOUR) -> bool:
        """Store temporary data"""
        key = f"temp:{temp_id}"
        return self.redis.set(key, data, expire)

    def get_temp_data(self, temp_id: str, default: Any = None) -> Any:
        """Get temporary data"""
        key = f"temp:{temp_id}"
        return self.redis.get(key, default)

    def delete_temp_data(self, temp_id: str) -> bool:
        """Delete temporary data"""
        key = f"temp:{temp_id}"
        return self.redis.delete(key)

    # Lock mechanism
    def acquire_lock(self, lock_name: str, expire: int = 30) -> bool:
        """Acquire distributed lock"""
        key = f"lock:{lock_name}"
        lock_id = datetime.now().isoformat()
        
        # Try to set the lock
        if self.redis.set(key, lock_id, expire):
            return True
        return False

    def release_lock(self, lock_name: str) -> bool:
        """Release distributed lock"""
        key = f"lock:{lock_name}"
        return self.redis.delete(key)

    # Generic cache methods with decorators
    def cache_result(self, key: str, func: Callable, expire: int = TimeConstants.CACHE_MEDIUM, 
                    *args, **kwargs) -> Any:
        """Cache function result"""
        cached_result = self.redis.get(key)
        
        if cached_result is not None:
            logger.debug(f"Cache hit for key: {key}")
            return cached_result
        
        logger.debug(f"Cache miss for key: {key}")
        result = func(*args, **kwargs)
        
        if result is not None:
            self.redis.set(key, result, expire)
        
        return result

    def invalidate_pattern(self, pattern: str) -> int:
        """Invalidate all keys matching pattern"""
        keys = self.redis.keys(pattern)
        if keys:
            for key in keys:
                self.redis.delete(key)
        return len(keys)

    def get_cache_info(self) -> Dict[str, Any]:
        """Get cache information"""
        info = self.redis.info()
        return {
            "connected": self.redis.is_connected(),
            "used_memory": info.get("used_memory_human", "N/A"),
            "total_commands_processed": info.get("total_commands_processed", 0),
            "keyspace_hits": info.get("keyspace_hits", 0),
            "keyspace_misses": info.get("keyspace_misses", 0),
            "connected_clients": info.get("connected_clients", 0)
        }

    def clear_all_cache(self) -> bool:
        """Clear all cache (use with caution)"""
        return self.redis.flushdb()

# Global cache service instance
cache_service = CacheService()