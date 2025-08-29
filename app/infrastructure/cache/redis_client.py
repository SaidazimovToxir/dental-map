import redis
import json
import pickle
from typing import Any, Optional, Dict, List
from datetime import timedelta
from app.config.settings import settings
from app.core.utils.logger import get_logger

logger = get_logger(__name__)

class RedisClient:
    def __init__(self):
        self.client = None
        self.connect()

    def connect(self):
        try:
            self.client = redis.Redis(
                host=settings.redis.host,
                port=settings.redis.port,
                db=settings.redis.db,
                password=settings.redis.password,
                decode_responses=True,
                socket_timeout=settings.redis.socket_timeout,
                max_connections=settings.redis.max_connections
            )
            
            # Test connection
            self.client.ping()
            logger.info("Redis connected successfully")
            
        except redis.RedisError as e:
            logger.error(f"Redis connection failed: {e}")
            self.client = None

    def is_connected(self) -> bool:
        if not self.client:
            return False
        try:
            self.client.ping()
            return True
        except:
            return False

    def set(self, key: str, value: Any, expire: Optional[int] = None) -> bool:
        if not self.is_connected():
            return False
        
        try:
            if isinstance(value, (dict, list)):
                value = json.dumps(value, ensure_ascii=False)
            elif not isinstance(value, (str, int, float)):
                value = str(value)
            
            result = self.client.set(key, value)
            
            if expire:
                self.client.expire(key, expire)
                
            return bool(result)
            
        except Exception as e:
            logger.error(f"Redis SET error for key {key}: {e}")
            return False

    def get(self, key: str, default: Any = None) -> Any:
        if not self.is_connected():
            return default
        
        try:
            value = self.client.get(key)
            
            if value is None:
                return default
            
            # Try to parse as JSON
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
                
        except Exception as e:
            logger.error(f"Redis GET error for key {key}: {e}")
            return default

    def delete(self, key: str) -> bool:
        if not self.is_connected():
            return False
        
        try:
            result = self.client.delete(key)
            return bool(result)
        except Exception as e:
            logger.error(f"Redis DELETE error for key {key}: {e}")
            return False

    def exists(self, key: str) -> bool:
        if not self.is_connected():
            return False
        
        try:
            return bool(self.client.exists(key))
        except Exception as e:
            logger.error(f"Redis EXISTS error for key {key}: {e}")
            return False

    def expire(self, key: str, seconds: int) -> bool:
        if not self.is_connected():
            return False
        
        try:
            return bool(self.client.expire(key, seconds))
        except Exception as e:
            logger.error(f"Redis EXPIRE error for key {key}: {e}")
            return False

    def ttl(self, key: str) -> int:
        if not self.is_connected():
            return -1
        
        try:
            return self.client.ttl(key)
        except Exception as e:
            logger.error(f"Redis TTL error for key {key}: {e}")
            return -1

    def keys(self, pattern: str = "*") -> List[str]:
        if not self.is_connected():
            return []
        
        try:
            return self.client.keys(pattern)
        except Exception as e:
            logger.error(f"Redis KEYS error for pattern {pattern}: {e}")
            return []

    def hset(self, name: str, mapping: Dict[str, Any]) -> bool:
        if not self.is_connected():
            return False
        
        try:
            # Convert dict values to JSON strings
            processed_mapping = {}
            for key, value in mapping.items():
                if isinstance(value, (dict, list)):
                    processed_mapping[key] = json.dumps(value, ensure_ascii=False)
                else:
                    processed_mapping[key] = str(value)
            
            result = self.client.hset(name, mapping=processed_mapping)
            return True
            
        except Exception as e:
            logger.error(f"Redis HSET error for hash {name}: {e}")
            return False

    def hget(self, name: str, key: str, default: Any = None) -> Any:
        if not self.is_connected():
            return default
        
        try:
            value = self.client.hget(name, key)
            
            if value is None:
                return default
            
            # Try to parse as JSON
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
                
        except Exception as e:
            logger.error(f"Redis HGET error for hash {name}, key {key}: {e}")
            return default

    def hgetall(self, name: str) -> Dict[str, Any]:
        if not self.is_connected():
            return {}
        
        try:
            data = self.client.hgetall(name)
            
            # Try to parse JSON values
            result = {}
            for key, value in data.items():
                try:
                    result[key] = json.loads(value)
                except (json.JSONDecodeError, TypeError):
                    result[key] = value
            
            return result
            
        except Exception as e:
            logger.error(f"Redis HGETALL error for hash {name}: {e}")
            return {}

    def hdel(self, name: str, *keys: str) -> bool:
        if not self.is_connected():
            return False
        
        try:
            result = self.client.hdel(name, *keys)
            return bool(result)
        except Exception as e:
            logger.error(f"Redis HDEL error for hash {name}: {e}")
            return False

    def incr(self, key: str, amount: int = 1) -> int:
        if not self.is_connected():
            return 0
        
        try:
            return self.client.incr(key, amount)
        except Exception as e:
            logger.error(f"Redis INCR error for key {key}: {e}")
            return 0

    def decr(self, key: str, amount: int = 1) -> int:
        if not self.is_connected():
            return 0
        
        try:
            return self.client.decr(key, amount)
        except Exception as e:
            logger.error(f"Redis DECR error for key {key}: {e}")
            return 0

    def sadd(self, name: str, *values: str) -> int:
        if not self.is_connected():
            return 0
        
        try:
            return self.client.sadd(name, *values)
        except Exception as e:
            logger.error(f"Redis SADD error for set {name}: {e}")
            return 0

    def srem(self, name: str, *values: str) -> int:
        if not self.is_connected():
            return 0
        
        try:
            return self.client.srem(name, *values)
        except Exception as e:
            logger.error(f"Redis SREM error for set {name}: {e}")
            return 0

    def smembers(self, name: str) -> set:
        if not self.is_connected():
            return set()
        
        try:
            return self.client.smembers(name)
        except Exception as e:
            logger.error(f"Redis SMEMBERS error for set {name}: {e}")
            return set()

    def sismember(self, name: str, value: str) -> bool:
        if not self.is_connected():
            return False
        
        try:
            return bool(self.client.sismember(name, value))
        except Exception as e:
            logger.error(f"Redis SISMEMBER error for set {name}: {e}")
            return False

    def flushdb(self) -> bool:
        if not self.is_connected():
            return False
        
        try:
            self.client.flushdb()
            return True
        except Exception as e:
            logger.error(f"Redis FLUSHDB error: {e}")
            return False

    def info(self) -> Dict[str, Any]:
        if not self.is_connected():
            return {}
        
        try:
            return self.client.info()
        except Exception as e:
            logger.error(f"Redis INFO error: {e}")
            return {}

# Global Redis instance
redis_client = RedisClient()