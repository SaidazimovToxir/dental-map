from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from datetime import datetime, timedelta
from .base_repository import BaseRepository
from app.core.models.appointment import Appointment, AppointmentStatusEnum

class AppointmentRepository(BaseRepository[Appointment]):
    def __init__(self, db: Session):
        super().__init__(db, Appointment)

    def get_by_user(self, user_id: int) -> List[Appointment]:
        return self.db.query(Appointment).filter(
            and_(Appointment.user_id == user_id, Appointment.is_deleted == False)
        ).order_by(desc(Appointment.appointment_date)).all()

    def get_by_dentist(self, dentist_id: int) -> List[Appointment]:
        return self.db.query(Appointment).filter(
            and_(Appointment.dentist_id == dentist_id, Appointment.is_deleted == False)
        ).order_by(desc(Appointment.appointment_date)).all()

    def get_pending_appointments(self) -> List[Appointment]:
        return self.db.query(Appointment).filter(
            and_(
                Appointment.status == AppointmentStatusEnum.PENDING,
                Appointment.is_deleted == False
            )
        ).all()

    def get_confirmed_appointments(self, dentist_id: int = None) -> List[Appointment]:
        query = self.db.query(Appointment).filter(
            and_(
                Appointment.status == AppointmentStatusEnum.CONFIRMED,
                Appointment.is_deleted == False
            )
        )
        
        if dentist_id:
            query = query.filter(Appointment.dentist_id == dentist_id)
            
        return query.all()

    def get_appointments_by_date_range(self, start_date: datetime, end_date: datetime, 
                                     dentist_id: int = None) -> List[Appointment]:
        query = self.db.query(Appointment).filter(
            and_(
                Appointment.appointment_date.between(start_date, end_date),
                Appointment.is_deleted == False
            )
        )
        
        if dentist_id:
            query = query.filter(Appointment.dentist_id == dentist_id)
            
        return query.order_by(Appointment.appointment_date).all()

    def get_today_appointments(self, dentist_id: int = None) -> List[Appointment]:
        today = datetime.utcnow().date()
        start_date = datetime.combine(today, datetime.min.time())
        end_date = datetime.combine(today, datetime.max.time())
        
        return self.get_appointments_by_date_range(start_date, end_date, dentist_id)

    def get_upcoming_appointments(self, days: int = 7) -> List[Appointment]:
        start_date = datetime.utcnow()
        end_date = start_date + timedelta(days=days)
        
        return self.db.query(Appointment).filter(
            and_(
                Appointment.appointment_date.between(start_date, end_date),
                Appointment.status == AppointmentStatusEnum.CONFIRMED,
                Appointment.is_deleted == False
            )
        ).order_by(Appointment.appointment_date).all()

    def get_appointments_needing_reminder_24h(self) -> List[Appointment]:
        start_time = datetime.utcnow() + timedelta(hours=23)
        end_time = datetime.utcnow() + timedelta(hours=25)
        
        return self.db.query(Appointment).filter(
            and_(
                Appointment.appointment_date.between(start_time, end_time),
                Appointment.status == AppointmentStatusEnum.CONFIRMED,
                Appointment.reminder_24h_sent.is_(None),
                Appointment.is_deleted == False
            )
        ).all()

    def get_appointments_needing_reminder_1h(self) -> List[Appointment]:
        start_time = datetime.utcnow() + timedelta(minutes=50)
        end_time = datetime.utcnow() + timedelta(minutes=70)
        
        return self.db.query(Appointment).filter(
            and_(
                Appointment.appointment_date.between(start_time, end_time),
                Appointment.status == AppointmentStatusEnum.CONFIRMED,
                Appointment.reminder_1h_sent.is_(None),
                Appointment.is_deleted == False
            )
        ).all()

    def mark_reminder_sent(self, appointment_id: int, reminder_type: str):
        appointment = self.get_by_id(appointment_id)
        if appointment:
            if reminder_type == "24h":
                appointment.reminder_24h_sent = datetime.utcnow()
            elif reminder_type == "1h":
                appointment.reminder_1h_sent = datetime.utcnow()
            self.db.commit()

    def get_statistics(self, dentist_id: int = None, days: int = 30) -> dict:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        query = self.db.query(Appointment).filter(
            and_(
                Appointment.created_at >= cutoff_date,
                Appointment.is_deleted == False
            )
        )
        
        if dentist_id:
            query = query.filter(Appointment.dentist_id == dentist_id)

        total = query.count()
        confirmed = query.filter(Appointment.status == AppointmentStatusEnum.CONFIRMED).count()
        completed = query.filter(Appointment.status == AppointmentStatusEnum.COMPLETED).count()
        cancelled = query.filter(Appointment.status == AppointmentStatusEnum.CANCELLED).count()
        
        return {
            "total": total,
            "confirmed": confirmed,
            "completed": completed,
            "cancelled": cancelled,
            "completion_rate": (completed / total * 100) if total > 0 else 0
        }