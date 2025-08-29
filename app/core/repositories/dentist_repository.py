from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from .base_repository import BaseRepository
from app.core.models.dentist import Dentist, DentistStatusEnum, DentistTypeEnum, WorkingHoursEnum

class DentistRepository(BaseRepository[Dentist]):
    def __init__(self, db: Session):
        super().__init__(db, Dentist)

    def get_by_telegram_id(self, telegram_id: int) -> Optional[Dentist]:
        return self.db.query(Dentist).filter(
            and_(Dentist.telegram_id == telegram_id, Dentist.is_deleted == False)
        ).first()

    def get_approved_dentists(self) -> List[Dentist]:
        return self.db.query(Dentist).filter(
            and_(
                Dentist.status == DentistStatusEnum.APPROVED,
                Dentist.is_active == True,
                Dentist.is_deleted == False
            )
        ).all()

    def get_pending_dentists(self) -> List[Dentist]:
        return self.db.query(Dentist).filter(
            and_(
                Dentist.status == DentistStatusEnum.PENDING,
                Dentist.is_deleted == False
            )
        ).all()

    def search_dentists(self, 
                       region: str = None,
                       district: str = None,
                       specialization: DentistTypeEnum = None,
                       working_hours: WorkingHoursEnum = None,
                       latitude: float = None,
                       longitude: float = None,
                       radius_km: float = 10) -> List[Dentist]:
        
        query = self.db.query(Dentist).filter(
            and_(
                Dentist.status == DentistStatusEnum.APPROVED,
                Dentist.is_active == True,
                Dentist.is_deleted == False
            )
        )

        if region:
            query = query.filter(Dentist.region == region)
        
        if district:
            query = query.filter(Dentist.district == district)
            
        if specialization:
            query = query.filter(Dentist.specialization == specialization)
            
        if working_hours:
            query = query.filter(Dentist.working_hours_type == working_hours)

        if latitude and longitude:
            lat_range = radius_km / 111.0
            lon_range = radius_km / (111.0 * abs(latitude))
            
            query = query.filter(
                and_(
                    Dentist.latitude.between(latitude - lat_range, latitude + lat_range),
                    Dentist.longitude.between(longitude - lon_range, longitude + lon_range)
                )
            )

        return query.order_by(desc(Dentist.rating)).all()

    def get_by_subscription_status(self, active: bool = True) -> List[Dentist]:
        from datetime import datetime
        
        if active:
            return self.db.query(Dentist).filter(
                and_(
                    Dentist.subscription_end_date > datetime.utcnow(),
                    Dentist.is_deleted == False
                )
            ).all()
        else:
            return self.db.query(Dentist).filter(
                or_(
                    Dentist.subscription_end_date <= datetime.utcnow(),
                    Dentist.subscription_end_date.is_(None)
                )
            ).filter(Dentist.is_deleted == False).all()

    def get_top_rated(self, limit: int = 10) -> List[Dentist]:
        return self.db.query(Dentist).filter(
            and_(
                Dentist.status == DentistStatusEnum.APPROVED,
                Dentist.is_active == True,
                Dentist.is_deleted == False
            )
        ).order_by(desc(Dentist.rating)).limit(limit).all()

    def update_rating(self, dentist_id: int, new_rating: float):
        dentist = self.get_by_id(dentist_id)
        if dentist:
            dentist.update_rating(new_rating)
            self.db.commit()