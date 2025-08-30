from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from .base_service import BaseService
from app.core.repositories.user_repository import UserRepository
from app.core.models.user import User

class UserService(BaseService[User]):
    def __init__(self, db: Session):
        self.repository = UserRepository(db)
        super().__init__(db, self.repository)

    def create_user(self, telegram_id: int, first_name: str, username: str = None, 
                   phone_number: str = None) -> User:
        user_data = {
            "telegram_id": telegram_id,
            "first_name": first_name,
            "username": username,
            "phone_number": phone_number
        }
        return self.repository.create(user_data)

    def get_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        return self.repository.get_by_telegram_id(telegram_id)

    def get_or_create_user(self, telegram_id: int, first_name: str, 
                          username: str = None, phone_number: str = None) -> User:
        user = self.get_by_telegram_id(telegram_id)
        if not user:
            user = self.create_user(telegram_id, first_name, username, phone_number)
        return user

    def update_phone_number(self, telegram_id: int, phone_number: str) -> Optional[User]:
        user = self.get_by_telegram_id(telegram_id)
        if user:
            return self.repository.update(user.id, {"phone_number": phone_number})
        return None

    def update_location(self, telegram_id: int, latitude: float = None, 
                       longitude: float = None, region: str = None, 
                       district: str = None) -> Optional[User]:
        user = self.get_by_telegram_id(telegram_id)
        if user:
            update_data = {}
            if latitude is not None:
                update_data["latitude"] = latitude
            if longitude is not None:
                update_data["longitude"] = longitude
            if region:
                update_data["region"] = region
            if district:
                update_data["district"] = district
            
            return self.repository.update(user.id, update_data)
        return None

    def update_location_by_region_district(self, telegram_id: int, region: str, district: str) -> Optional[User]:
        """Update user location by region and district names"""
        user = self.get_by_telegram_id(telegram_id)
        if user:
            update_data = {
                "region": region,
                "district": district
            }
            return self.repository.update(user.id, update_data)
        return None

    def update_language(self, telegram_id: int, language: str) -> Optional[User]:
        user = self.get_by_telegram_id(telegram_id)
        if user:
            return self.repository.update(user.id, {"language": language})
        return None

    def update_profile(self, telegram_id: int, profile_data: Dict[str, Any]) -> Optional[User]:
        user = self.get_by_telegram_id(telegram_id)
        if user:
            return self.repository.update(user.id, profile_data)
        return None

    def update_last_activity(self, telegram_id: int):
        return self.repository.update_last_activity(telegram_id)

    def complete_registration(self, telegram_id: int) -> Optional[User]:
        """Mark user registration as complete"""
        user = self.get_by_telegram_id(telegram_id)
        if user:
            # Update registration status if needed
            return self.repository.update(user.id, {"registration_completed": True})
        return None

    def search_users_by_location(self, latitude: float, longitude: float, 
                                radius_km: float = 10) -> List[User]:
        return self.repository.get_by_location(latitude, longitude, radius_km)

    def get_users_by_region(self, region: str) -> List[User]:
        return self.repository.get_by_region(region)

    def get_active_users(self, days: int = 30) -> List[User]:
        return self.repository.get_active_users(days)

    def get_user_statistics(self) -> Dict[str, int]:
        total_users = self.count()
        active_users_30d = len(self.get_active_users(30))
        active_users_7d = len(self.get_active_users(7))
        
        return {
            "total_users": total_users,
            "active_users_30d": active_users_30d,
            "active_users_7d": active_users_7d
        }