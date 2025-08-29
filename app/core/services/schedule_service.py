"""
Schedule service for managing dentist schedules
"""
from typing import List, Dict, Optional, Any
from sqlalchemy.orm import Session
from datetime import datetime, time, timedelta
from app.core.models.appointment import Appointment
from app.core.models.dentist import Dentist
from app.core.services.base_service import BaseService
from app.core.utils.logger import get_logger

logger = get_logger(__name__)


class ScheduleService(BaseService):
    """Schedule service for managing dentist schedules"""
    
    def __init__(self, db: Session):
        super().__init__(db, Appointment)
    
    def get_dentist_schedule(self, dentist_id: int, date: datetime) -> List[Dict]:
        """
        Get dentist schedule for a specific date
        
        Args:
            dentist_id: Dentist ID
            date: Date to get schedule for
        
        Returns:
            List of schedule slots
        """
        try:
            # Get appointments for the dentist on the specified date
            appointments = self.db.query(Appointment).filter(
                Appointment.dentist_id == dentist_id,
                Appointment.appointment_date >= date.replace(hour=0, minute=0, second=0),
                Appointment.appointment_date < date.replace(hour=23, minute=59, second=59),
                Appointment.status.in_(['confirmed', 'pending'])
            ).all()
            
            # Create schedule slots (simplified - 9 AM to 6 PM, 1-hour slots)
            schedule_slots = []
            start_time = time(9, 0)  # 9:00 AM
            end_time = time(18, 0)   # 6:00 PM
            
            current_time = start_time
            while current_time < end_time:
                slot_start = datetime.combine(date.date(), current_time)
                slot_end = slot_start + timedelta(hours=1)
                
                # Check if slot is occupied
                is_occupied = any(
                    apt.appointment_date >= slot_start and 
                    apt.appointment_date < slot_end 
                    for apt in appointments
                )
                
                schedule_slots.append({
                    'time': current_time.strftime('%H:%M'),
                    'start_time': slot_start,
                    'end_time': slot_end,
                    'is_available': not is_occupied,
                    'appointment_id': None
                })
                
                # Move to next hour
                current_time = (datetime.combine(date.date(), current_time) + timedelta(hours=1)).time()
            
            return schedule_slots
            
        except Exception as e:
            logger.error(f"Error getting dentist schedule: {e}")
            return []
    
    def get_available_slots(self, dentist_id: int, date: datetime) -> List[Dict]:
        """
        Get available appointment slots for a dentist on a specific date
        
        Args:
            dentist_id: Dentist ID
            date: Date to check availability
        
        Returns:
            List of available time slots
        """
        try:
            schedule = self.get_dentist_schedule(dentist_id, date)
            available_slots = [slot for slot in schedule if slot['is_available']]
            return available_slots
            
        except Exception as e:
            logger.error(f"Error getting available slots: {e}")
            return []
    
    def book_appointment_slot(self, dentist_id: int, user_id: int, appointment_date: datetime, 
                            patient_name: str, patient_phone: str, complaint: str = None) -> Optional[Appointment]:
        """
        Book an appointment slot
        
        Args:
            dentist_id: Dentist ID
            user_id: User ID
            appointment_date: Appointment date and time
            patient_name: Patient name
            patient_phone: Patient phone number
            complaint: Patient complaint (optional)
        
        Returns:
            Created appointment or None if failed
        """
        try:
            # Check if slot is available
            available_slots = self.get_available_slots(dentist_id, appointment_date)
            
            slot_start = appointment_date.replace(minute=0, second=0, microsecond=0)
            slot_end = slot_start + timedelta(hours=1)
            
            is_available = any(
                slot['start_time'] == slot_start and slot['is_available']
                for slot in available_slots
            )
            
            if not is_available:
                logger.warning(f"Slot not available for dentist {dentist_id} at {appointment_date}")
                return None
            
            # Create appointment
            appointment = Appointment(
                dentist_id=dentist_id,
                user_id=user_id,
                appointment_date=appointment_date,
                patient_name=patient_name,
                patient_phone=patient_phone,
                complaint=complaint,
                status='pending'
            )
            
            self.db.add(appointment)
            self.db.commit()
            
            logger.info(f"Appointment booked: {appointment.id}")
            return appointment
            
        except Exception as e:
            logger.error(f"Error booking appointment: {e}")
            self.db.rollback()
            return None
    
    def cancel_appointment(self, appointment_id: int, user_id: int) -> bool:
        """
        Cancel an appointment
        
        Args:
            appointment_id: Appointment ID
            user_id: User ID (for verification)
        
        Returns:
            True if cancelled successfully, False otherwise
        """
        try:
            appointment = self.db.query(Appointment).filter(
                Appointment.id == appointment_id,
                Appointment.user_id == user_id
            ).first()
            
            if not appointment:
                logger.warning(f"Appointment {appointment_id} not found for user {user_id}")
                return False
            
            # Check if appointment can be cancelled (not too close to appointment time)
            time_until_appointment = appointment.appointment_date - datetime.now()
            if time_until_appointment.total_seconds() < 3600:  # Less than 1 hour
                logger.warning(f"Appointment {appointment_id} cannot be cancelled (too close)")
                return False
            
            appointment.status = 'cancelled'
            appointment.cancelled_at = datetime.now()
            
            self.db.commit()
            
            logger.info(f"Appointment {appointment_id} cancelled successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error cancelling appointment: {e}")
            self.db.rollback()
            return False
    
    def get_dentist_appointments(self, dentist_id: int, status: str = None, 
                               start_date: datetime = None, end_date: datetime = None) -> List[Appointment]:
        """
        Get appointments for a dentist with optional filters
        
        Args:
            dentist_id: Dentist ID
            status: Appointment status filter (optional)
            start_date: Start date filter (optional)
            end_date: End date filter (optional)
        
        Returns:
            List of appointments
        """
        try:
            query = self.db.query(Appointment).filter(Appointment.dentist_id == dentist_id)
            
            if status:
                query = query.filter(Appointment.status == status)
            
            if start_date:
                query = query.filter(Appointment.appointment_date >= start_date)
            
            if end_date:
                query = query.filter(Appointment.appointment_date <= end_date)
            
            appointments = query.order_by(Appointment.appointment_date).all()
            return appointments
            
        except Exception as e:
            logger.error(f"Error getting dentist appointments: {e}")
            return []
    
    def get_user_appointments(self, user_id: int, status: str = None) -> List[Appointment]:
        """
        Get appointments for a user
        
        Args:
            user_id: User ID
            status: Appointment status filter (optional)
        
        Returns:
            List of appointments
        """
        try:
            query = self.db.query(Appointment).filter(Appointment.user_id == user_id)
            
            if status:
                query = query.filter(Appointment.status == status)
            
            appointments = query.order_by(Appointment.appointment_date.desc()).all()
            return appointments
            
        except Exception as e:
            logger.error(f"Error getting user appointments: {e}")
            return []
    
    def update_appointment_status(self, appointment_id: int, status: str, 
                                notes: str = None) -> bool:
        """
        Update appointment status
        
        Args:
            appointment_id: Appointment ID
            status: New status
            notes: Additional notes (optional)
        
        Returns:
            True if updated successfully, False otherwise
        """
        try:
            appointment = self.db.query(Appointment).filter(
                Appointment.id == appointment_id
            ).first()
            
            if not appointment:
                logger.warning(f"Appointment {appointment_id} not found")
                return False
            
            appointment.status = status
            if notes:
                appointment.notes = notes
            
            appointment.updated_at = datetime.now()
            
            self.db.commit()
            
            logger.info(f"Appointment {appointment_id} status updated to {status}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating appointment status: {e}")
            self.db.rollback()
            return False
    
    def get_schedule_statistics(self, dentist_id: int, start_date: datetime, 
                              end_date: datetime) -> Dict[str, Any]:
        """
        Get schedule statistics for a dentist
        
        Args:
            dentist_id: Dentist ID
            start_date: Start date
            end_date: End date
        
        Returns:
            Statistics dictionary
        """
        try:
            appointments = self.get_dentist_appointments(dentist_id, start_date=start_date, end_date=end_date)
            
            total_appointments = len(appointments)
            confirmed_appointments = len([apt for apt in appointments if apt.status == 'confirmed'])
            cancelled_appointments = len([apt for apt in appointments if apt.status == 'cancelled'])
            completed_appointments = len([apt for apt in appointments if apt.status == 'completed'])
            
            # Calculate average appointments per day
            days = (end_date - start_date).days + 1
            avg_per_day = total_appointments / days if days > 0 else 0
            
            statistics = {
                'total_appointments': total_appointments,
                'confirmed_appointments': confirmed_appointments,
                'cancelled_appointments': cancelled_appointments,
                'completed_appointments': completed_appointments,
                'avg_appointments_per_day': round(avg_per_day, 2),
                'period_days': days
            }
            
            return statistics
            
        except Exception as e:
            logger.error(f"Error getting schedule statistics: {e}")
            return {}
