from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from .base_service import BaseService
from app.core.repositories.dentist_repository import DentistRepository
from app.core.models.dentist import Dentist, DentistStatusEnum, DentistTypeEnum, WorkingHoursEnum

class DentistService(BaseService[Dentist]):
    def __init__(self, db: Session):
        self.repository = DentistRepository(db)
        super().__init__(db, self.repository)

    def create_dentist(self, dentist_data: Dict[str, Any]) -> Dentist:
        dentist_data["status"] = DentistStatusEnum.PENDING
        if "telegram_username" in dentist_data:
            dentist_data["username"] = dentist_data.pop("telegram_username")
        return self.repository.create(dentist_data)


    def create_dentist_application(self, telegram_id: int, first_name: str, last_name: str,
                                  phone_number: str, clinic_name: str, clinic_address: str,
                                  latitude: float, longitude: float, region: str, district: str,
                                  specialization: DentistTypeEnum, experience_years: int) -> Dentist:
        dentist_data = {
            "telegram_id": telegram_id,
            "first_name": first_name,
            "last_name": last_name,
            "phone_number": phone_number,
            "clinic_name": clinic_name,
            "clinic_address": clinic_address,
            "latitude": latitude,
            "longitude": longitude,
            "region": region,
            "district": district,
            "specialization": specialization,
            "experience_years": experience_years,
            "status": DentistStatusEnum.PENDING
        }
        return self.repository.create(dentist_data)

    def get_by_telegram_id(self, telegram_id: int) -> Optional[Dentist]:
        return self.repository.get_by_telegram_id(telegram_id)

    def get_approved_dentists(self) -> List[Dentist]:
        return self.repository.get_approved_dentists()

    def get_pending_dentists(self) -> List[Dentist]:
        return self.repository.get_pending_dentists()

    def search_dentists(self, region: str = None, district: str = None,
                       specialization: DentistTypeEnum = None,
                       working_hours: WorkingHoursEnum = None,
                       latitude: float = None, longitude: float = None,
                       radius_km: float = 10) -> List[Dentist]:
        return self.repository.search_dentists(
            region, district, specialization, working_hours, 
            latitude, longitude, radius_km
        )

    def approve_dentist(self, dentist_id: int, admin_id: int) -> Optional[Dentist]:
        from datetime import datetime
        update_data = {
            "status": DentistStatusEnum.APPROVED,
            "is_verified": True,
            "approved_by": admin_id,
            "approved_at": datetime.utcnow()
        }
        return self.repository.update(dentist_id, update_data)

    def reject_dentist(self, dentist_id: int, admin_id: int, reason: str = None) -> Optional[Dentist]:
        update_data = {
            "status": DentistStatusEnum.REJECTED,
            "approved_by": admin_id,
            "rejection_reason": reason
        }
        return self.repository.update(dentist_id, update_data)

    def suspend_dentist(self, dentist_id: int, reason: str = None) -> Optional[Dentist]:
        update_data = {
            "status": DentistStatusEnum.SUSPENDED,
            "is_active": False
        }
        if reason:
            update_data["rejection_reason"] = reason
        return self.repository.update(dentist_id, update_data)

    def reactivate_dentist(self, dentist_id: int) -> Optional[Dentist]:
        update_data = {
            "status": DentistStatusEnum.APPROVED,
            "is_active": True,
            "rejection_reason": None
        }
        return self.repository.update(dentist_id, update_data)

    def update_profile(self, telegram_id: int, profile_data: Dict[str, Any]) -> Optional[Dentist]:
        dentist = self.get_by_telegram_id(telegram_id)
        if dentist:
            return self.repository.update(dentist.id, profile_data)
        return None

    def update_subscription(self, dentist_id: int, subscription_end_date) -> Optional[Dentist]:
        update_data = {
            "subscription_end_date": subscription_end_date,
            "status": DentistStatusEnum.APPROVED if subscription_end_date else DentistStatusEnum.INACTIVE
        }
        return self.repository.update(dentist_id, update_data)

    def get_dentists_with_expired_subscriptions(self) -> List[Dentist]:
        return self.repository.get_by_subscription_status(active=False)

    def get_dentists_with_active_subscriptions(self) -> List[Dentist]:
        return self.repository.get_by_subscription_status(active=True)

    def get_top_rated_dentists(self, limit: int = 10) -> List[Dentist]:
        return self.repository.get_top_rated(limit)

    def update_rating(self, dentist_id: int, new_rating: float):
        return self.repository.update_rating(dentist_id, new_rating)

    def get_dentist_statistics(self) -> Dict[str, int]:
        total = self.count()
        approved = len(self.get_approved_dentists())
        pending = len(self.get_pending_dentists())
        active_subscription = len(self.get_dentists_with_active_subscriptions())
        
        return {
            "total_dentists": total,
            "approved_dentists": approved,
            "pending_dentists": pending,
            "active_subscriptions": active_subscription,
            "approval_rate": (approved / total * 100) if total > 0 else 0
        }