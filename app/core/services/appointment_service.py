from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime
from .base_service import BaseService
from app.core.repositories.appointment_repository import AppointmentRepository
from app.core.models.appointment import Appointment, AppointmentStatusEnum, AppointmentTypeEnum

class AppointmentService(BaseService[Appointment]):
    def __init__(self, db: Session):
        self.repository = AppointmentRepository(db)
        super().__init__(db, self.repository)

    def create_appointment(self, user_id: int, dentist_id: int, appointment_date: datetime,
                          patient_name: str, patient_phone: str, patient_age: int = None,
                          appointment_type: AppointmentTypeEnum = AppointmentTypeEnum.CONSULTATION,
                          complaint: str = None, notes: str = None) -> Appointment:
        appointment_data = {
            "user_id": user_id,
            "dentist_id": dentist_id,
            "appointment_date": appointment_date,
            "patient_name": patient_name,
            "patient_phone": patient_phone,
            "patient_age": patient_age,
            "appointment_type": appointment_type,
            "complaint": complaint,
            "notes": notes,
            "status": AppointmentStatusEnum.PENDING
        }
        return self.repository.create(appointment_data)

    def get_user_appointments(self, user_id: int) -> List[Appointment]:
        return self.repository.get_by_user(user_id)

    def get_dentist_appointments(self, dentist_id: int) -> List[Appointment]:
        return self.repository.get_by_dentist(dentist_id)

    def get_pending_appointments(self) -> List[Appointment]:
        return self.repository.get_pending_appointments()

    def get_confirmed_appointments(self, dentist_id: int = None) -> List[Appointment]:
        return self.repository.get_confirmed_appointments(dentist_id)

    def get_today_appointments(self, dentist_id: int = None) -> List[Appointment]:
        return self.repository.get_today_appointments(dentist_id)

    def get_upcoming_appointments(self, days: int = 7) -> List[Appointment]:
        return self.repository.get_upcoming_appointments(days)

    def confirm_appointment(self, appointment_id: int) -> Optional[Appointment]:
        appointment = self.get_by_id(appointment_id)
        if appointment and appointment.can_be_confirmed:
            appointment.confirm()
            self.db.commit()
            return appointment
        return None

    def reject_appointment(self, appointment_id: int, reason: str = None) -> Optional[Appointment]:
        appointment = self.get_by_id(appointment_id)
        if appointment and appointment.status == AppointmentStatusEnum.PENDING:
            appointment.reject(reason)
            self.db.commit()
            return appointment
        return None

    def cancel_appointment(self, appointment_id: int, cancelled_by: str, 
                          reason: str = None) -> Optional[Appointment]:
        appointment = self.get_by_id(appointment_id)
        if appointment and appointment.can_be_cancelled:
            appointment.cancel(reason, cancelled_by)
            self.db.commit()
            return appointment
        return None

    def complete_appointment(self, appointment_id: int, final_price: float = None) -> Optional[Appointment]:
        appointment = self.get_by_id(appointment_id)
        if appointment and appointment.status == AppointmentStatusEnum.CONFIRMED:
            appointment.complete(final_price)
            self.db.commit()
            return appointment
        return None

    def mark_no_show(self, appointment_id: int) -> Optional[Appointment]:
        appointment = self.get_by_id(appointment_id)
        if appointment and appointment.status == AppointmentStatusEnum.CONFIRMED:
            appointment.mark_no_show()
            self.db.commit()
            return appointment
        return None

    def get_appointments_needing_24h_reminder(self) -> List[Appointment]:
        return self.repository.get_appointments_needing_reminder_24h()

    def get_appointments_needing_1h_reminder(self) -> List[Appointment]:
        return self.repository.get_appointments_needing_reminder_1h()

    def mark_reminder_sent(self, appointment_id: int, reminder_type: str):
        return self.repository.mark_reminder_sent(appointment_id, reminder_type)

    def reschedule_appointment(self, appointment_id: int, new_date: datetime) -> Optional[Appointment]:
        appointment = self.get_by_id(appointment_id)
        if appointment and appointment.can_be_cancelled:
            update_data = {
                "appointment_date": new_date,
                "status": AppointmentStatusEnum.PENDING
            }
            return self.repository.update(appointment_id, update_data)
        return None

    def get_appointments_by_date_range(self, start_date: datetime, end_date: datetime,
                                     dentist_id: int = None) -> List[Appointment]:
        return self.repository.get_appointments_by_date_range(start_date, end_date, dentist_id)

    def get_appointment_statistics(self, dentist_id: int = None, days: int = 30) -> Dict[str, Any]:
        return self.repository.get_statistics(dentist_id, days)

    def can_book_appointment(self, dentist_id: int, appointment_date: datetime) -> bool:
        # Check if the time slot is available
        existing_appointments = self.repository.get_appointments_by_date_range(
            appointment_date, appointment_date, dentist_id
        )
        
        for apt in existing_appointments:
            if apt.status in [AppointmentStatusEnum.CONFIRMED, AppointmentStatusEnum.PENDING]:
                # Check if there's a time conflict (assuming 1-hour slots)
                time_diff = abs((apt.appointment_date - appointment_date).total_seconds())
                if time_diff < 3600:  # Less than 1 hour
                    return False
        
        return True