from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_
from .base_repository import BaseRepository
from app.core.models.user import User

class UserRepository(BaseRepository[User]):
    def __init__(self, db: Session):
        super().__init__(db, User)

    def get_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        return self.db.query(User).filter(
            and_(User.telegram_id == telegram_id, User.is_deleted == False)
        ).first()

    def get_by_phone(self, phone_number: str) -> Optional[User]:
        return self.db.query(User).filter(
            and_(User.phone_number == phone_number, User.is_deleted == False)
        ).first()

    def get_by_region(self, region: str) -> List[User]:
        return self.db.query(User).filter(
            and_(User.region == region, User.is_deleted == False)
        ).all()

    def get_by_location(self, latitude: float, longitude: float, radius_km: float = 10) -> List[User]:
        # Simplified distance calculation
        lat_range = radius_km / 111.0  # Approximate km to degrees
        lon_range = radius_km / (111.0 * abs(latitude))
        
        return self.db.query(User).filter(
            and_(
                User.latitude.between(latitude - lat_range, latitude + lat_range),
                User.longitude.between(longitude - lon_range, longitude + lon_range),
                User.is_deleted == False
            )
        ).all()

    def update_last_activity(self, telegram_id: int):
        user = self.get_by_telegram_id(telegram_id)
        if user:
            from datetime import datetime
            user.last_activity = datetime.utcnow()
            user.message_count += 1
            self.db.commit()

    def get_active_users(self, days: int = 30) -> List[User]:
        from datetime import datetime, timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        return self.db.query(User).filter(
            and_(
                User.last_activity >= cutoff_date,
                User.is_deleted == False
            )
        ).all()