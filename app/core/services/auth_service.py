from typing import Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import hashlib
import secrets
import jwt

from app.config.settings import settings
from app.core.models.user import User
from app.core.models.dentist import Dentist
from app.core.models.admin import Admin
from app.core.services.user_service import UserService
from app.core.services.dentist_service import DentistService
from app.core.services.admin_service import AdminService
from app.infrastructure.cache.cache_service import cache_service
from app.core.utils.exceptions import AuthenticationException, AccessDeniedException
from app.core.utils.logger import get_logger

logger = get_logger(__name__)


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.user_service = UserService(db)
        self.dentist_service = DentistService(db)
        self.admin_service = AdminService(db)

    def authenticate_user(self, telegram_id: int, first_name: str, 
                         username: str = None) -> Tuple[User, bool]:
        """
        Foydalanuvchini autentifikatsiya qilish yoki yangi yaratish
        
        Returns:
            Tuple[User, is_new_user]
        """
        try:
            # Mavjud foydalanuvchini topish
            user = self.user_service.get_by_telegram_id(telegram_id)
            
            if user:
                # Mavjud foydalanuvchini yangilash
                if user.first_name != first_name or user.username != username:
                    update_data = {
                        'first_name': first_name,
                        'username': username
                    }
                    user = self.user_service.update_user(telegram_id, update_data)
                
                # Faollik vaqtini yangilash
                self.user_service.update_last_activity(telegram_id)
                
                return user, False
            else:
                # Yangi foydalanuvchi yaratish
                user_data = {
                    'telegram_id': telegram_id,
                    'first_name': first_name,
                    'username': username
                }
                
                user = self.user_service.create_user(**user_data)
                logger.info(f"New user created: {telegram_id}")
                
                return user, True
                
        except Exception as e:
            logger.error(f"Error authenticating user {telegram_id}: {e}")
            raise AuthenticationException(f"User authentication failed: {e}")

    def authenticate_dentist(self, telegram_id: int) -> Optional[Dentist]:
        """
        Stomatolog autentifikatsiyasi
        """
        try:
            dentist = self.dentist_service.get_by_telegram_id(telegram_id)
            
            if not dentist:
                return None
            
            # Stomatolog holati tekshirish
            if not dentist.is_approved:
                raise AccessDeniedException("Dentist not approved")
            
            # Obuna holati tekshirish
            if not dentist.has_active_subscription:
                raise AccessDeniedException("Subscription expired")
            
            # Faollik vaqtini yangilash
            self.dentist_service.update_last_activity(telegram_id)
            
            return dentist
            
        except Exception as e:
            logger.error(f"Error authenticating dentist {telegram_id}: {e}")
            raise AuthenticationException(f"Dentist authentication failed: {e}")

    def authenticate_admin(self, telegram_id: int) -> Optional[Admin]:
        """
        Admin autentifikatsiyasi
        """
        try:
            admin = self.admin_service.get_by_telegram_id(telegram_id)
            
            if not admin:
                return None
            
            if not admin.is_active:
                raise AccessDeniedException("Admin account is not active")
            
            # Login qilish
            self.admin_service.login_admin(telegram_id)
            
            return admin
            
        except Exception as e:
            logger.error(f"Error authenticating admin {telegram_id}: {e}")
            raise AuthenticationException(f"Admin authentication failed: {e}")

    def check_user_permissions(self, telegram_id: int, required_role: str) -> bool:
        """
        Foydalanuvchi huquqlarini tekshirish
        
        Args:
            telegram_id: Telegram user ID
            required_role: 'user', 'dentist', 'admin', 'super_admin'
        """
        try:
            if required_role == 'user':
                user = self.user_service.get_by_telegram_id(telegram_id)
                return user is not None and user.is_active
            
            elif required_role == 'dentist':
                dentist = self.dentist_service.get_by_telegram_id(telegram_id)
                return (dentist is not None and 
                       dentist.is_approved and 
                       dentist.has_active_subscription)
            
            elif required_role == 'admin':
                admin = self.admin_service.get_by_telegram_id(telegram_id)
                return admin is not None and admin.is_active
            
            elif required_role == 'super_admin':
                return self.admin_service.is_super_admin(telegram_id)
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking permissions for {telegram_id}: {e}")
            return False

    def check_admin_permission(self, telegram_id: int, permission: str) -> bool:
        """
        Admin huquqini tekshirish
        """
        try:
            return self.admin_service.has_permission(telegram_id, permission)
        except Exception as e:
            logger.error(f"Error checking admin permission {permission} for {telegram_id}: {e}")
            return False

    def generate_session_token(self, user_id: int, user_type: str, 
                             expires_in: int = 86400) -> str:
        """
        Session token yaratish
        
        Args:
            user_id: User ID
            user_type: 'user', 'dentist', 'admin'
            expires_in: Token muddati (seconds)
        """
        try:
            payload = {
                'user_id': user_id,
                'user_type': user_type,
                'iat': datetime.utcnow(),
                'exp': datetime.utcnow() + timedelta(seconds=expires_in),
                'jti': secrets.token_urlsafe(16)  # Unique token ID
            }
            
            token = jwt.encode(payload, settings.secret_key, algorithm='HS256')
            
            # Token ni cache ga saqlash
            cache_key = f"session_token:{token}"
            cache_service.set(cache_key, payload, expires_in)
            
            return token
            
        except Exception as e:
            logger.error(f"Error generating session token: {e}")
            raise AuthenticationException("Failed to generate session token")

    def validate_session_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Session token ni tekshirish
        """
        try:
            # Cache dan tekshirish
            cache_key = f"session_token:{token}"
            cached_payload = cache_service.get(cache_key)
            
            if cached_payload:
                return cached_payload
            
            # JWT token ni decode qilish
            payload = jwt.decode(token, settings.secret_key, algorithms=['HS256'])
            
            # Token hali ham valid ekanligini tekshirish
            if datetime.utcnow() > datetime.fromisoformat(payload['exp']):
                return None
            
            return payload
            
        except jwt.ExpiredSignatureError:
            logger.warning("Session token expired")
            return None
        except jwt.InvalidTokenError:
            logger.warning("Invalid session token")
            return None
        except Exception as e:
            logger.error(f"Error validating session token: {e}")
            return None

    def revoke_session_token(self, token: str) -> bool:
        """
        Session token ni bekor qilish
        """
        try:
            cache_key = f"session_token:{token}"
            return cache_service.delete(cache_key)
        except Exception as e:
            logger.error(f"Error revoking session token: {e}")
            return False

    def generate_api_key(self, user_id: int, user_type: str) -> str:
        """
        API kaliti yaratish (kelajakda API uchun)
        """
        try:
            # API key components
            timestamp = str(int(datetime.utcnow().timestamp()))
            user_data = f"{user_id}:{user_type}:{timestamp}"
            
            # Generate hash
            api_key = hashlib.sha256(
                f"{user_data}:{settings.secret_key}".encode()
            ).hexdigest()[:32]
            
            # Store in cache with long expiry
            cache_key = f"api_key:{api_key}"
            api_data = {
                'user_id': user_id,
                'user_type': user_type,
                'created_at': timestamp
            }
            
            # API keys expire after 1 year
            cache_service.set(cache_key, api_data, 31536000)
            
            return api_key
            
        except Exception as e:
            logger.error(f"Error generating API key: {e}")
            raise AuthenticationException("Failed to generate API key")

    def validate_api_key(self, api_key: str) -> Optional[Dict[str, Any]]:
        """
        API kalitini tekshirish
        """
        try:
            cache_key = f"api_key:{api_key}"
            return cache_service.get(cache_key)
        except Exception as e:
            logger.error(f"Error validating API key: {e}")
            return None

    def create_password_hash(self, password: str) -> str:
        """
        Parol hash yaratish (kelajakda kerak bo'lsa)
        """
        salt = secrets.token_hex(16)
        password_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
        return f"{salt}:{password_hash.hex()}"

    def verify_password(self, password: str, password_hash: str) -> bool:
        """
        Parol tekshirish
        """
        try:
            salt, stored_hash = password_hash.split(':')
            password_hash_new = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
            return password_hash_new.hex() == stored_hash
        except Exception:
            return False

    def get_user_context(self, telegram_id: int) -> Optional[Dict[str, Any]]:
        """
        Foydalanuvchi kontekstini olish (kim ekanligini aniqlash)
        """
        try:
            context = {
                'telegram_id': telegram_id,
                'roles': [],
                'permissions': [],
                'user_data': None
            }
            
            # User tekshirish
            user = self.user_service.get_by_telegram_id(telegram_id)
            if user and user.is_active:
                context['roles'].append('user')
                context['user_data'] = {
                    'type': 'user',
                    'id': user.id,
                    'name': user.full_name,
                    'language': user.language.value
                }
            
            # Dentist tekshirish
            dentist = self.dentist_service.get_by_telegram_id(telegram_id)
            if dentist and dentist.is_approved:
                context['roles'].append('dentist')
                context['user_data'] = {
                    'type': 'dentist',
                    'id': dentist.id,
                    'name': dentist.full_name,
                    'clinic': dentist.clinic_name,
                    'has_subscription': dentist.has_active_subscription
                }
            
            # Admin tekshirish
            admin = self.admin_service.get_by_telegram_id(telegram_id)
            if admin and admin.is_active:
                context['roles'].append('admin')
                context['permissions'] = self._get_admin_permissions(admin)
                context['user_data'] = {
                    'type': 'admin',
                    'id': admin.id,
                    'name': admin.full_name,
                    'role': admin.role.value,
                    'is_super_admin': admin.is_super_admin
                }
            
            return context if context['roles'] else None
            
        except Exception as e:
            logger.error(f"Error getting user context for {telegram_id}: {e}")
            return None

    def _get_admin_permissions(self, admin: Admin) -> list:
        """
        Admin huquqlarini ro'yxat shaklida olish
        """
        permissions = []
        
        if admin.can_manage_users:
            permissions.append('manage_users')
        if admin.can_manage_dentists:
            permissions.append('manage_dentists')
        if admin.can_manage_appointments:
            permissions.append('manage_appointments')
        if admin.can_manage_payments:
            permissions.append('manage_payments')
        if admin.can_view_statistics:
            permissions.append('view_statistics')
        if admin.can_export_data:
            permissions.append('export_data')
        if admin.can_send_broadcasts:
            permissions.append('send_broadcasts')
        if admin.can_moderate_reviews:
            permissions.append('moderate_reviews')
        
        return permissions

    def logout_user(self, telegram_id: int) -> bool:
        """
        Foydalanuvchini logout qilish (session tozalash)
        """
        try:
            # User session'larini tozalash
            pattern = f"session_token:*"
            tokens = cache_service.keys(pattern)
            
            for token_key in tokens:
                token_data = cache_service.get(token_key)
                if token_data and token_data.get('telegram_id') == telegram_id:
                    cache_service.delete(token_key)
            
            # User cache'ini tozalash
            cache_service.clear_user_data(telegram_id)
            cache_service.clear_user_state(telegram_id)
            
            return True
            
        except Exception as e:
            logger.error(f"Error logging out user {telegram_id}: {e}")
            return False