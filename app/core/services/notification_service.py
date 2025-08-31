from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from .base_service import BaseService
from app.core.repositories.notification_repository import NotificationRepository
from app.core.models.notification import (
    Notification, NotificationTypeEnum, NotificationStatusEnum, NotificationTargetEnum
)
from app.config.bot_config import bot

class NotificationService(BaseService[Notification]):
    def __init__(self, db: Session):
        self.repository = NotificationRepository(db)
        super().__init__(db, self.repository)

    def create_notification(self, title: str, message: str, notification_type: NotificationTypeEnum,
                           target_type: NotificationTargetEnum, user_id: int = None,
                           dentist_id: int = None, appointment_id: int = None,
                           scheduled_at: datetime = None, extra_data: Dict = None,
                           language: str = "uz") -> Notification:
        notification_data = {
            "title": title,
            "message": message,
            "notification_type": notification_type,
            "target_type": target_type,
            "user_id": user_id,
            "dentist_id": dentist_id,
            "appointment_id": appointment_id,
            "scheduled_at": scheduled_at,
            "extra_data": extra_data,
            "language": language
        }
        return self.repository.create(notification_data)

    def create_appointment_reminder(self, appointment_id: int, reminder_type: str = "24h") -> Notification:
        from app.core.repositories.appointment_repository import AppointmentRepository
        appointment_repo = AppointmentRepository(self.db)
        appointment = appointment_repo.get_by_id(appointment_id)
        
        if not appointment:
            return None

        if reminder_type == "24h":
            title = "Qabul eslatmasi"
            message = f"Sizning {appointment.dentist.full_name} bilan qabulingiz ertaga soat {appointment.appointment_date.strftime('%H:%M')} da"
        else:  # 1h
            title = "Qabul eslatmasi"
            message = f"Sizning {appointment.dentist.full_name} bilan qabulingiz 1 soatdan keyin boshlanadi"

        return self.create_notification(
            title=title,
            message=message,
            notification_type=NotificationTypeEnum.APPOINTMENT_REMINDER,
            target_type=NotificationTargetEnum.USER,
            user_id=appointment.user_id,
            appointment_id=appointment_id
        )

    def create_appointment_confirmation(self, appointment_id: int) -> Notification:
        from app.core.repositories.appointment_repository import AppointmentRepository
        appointment_repo = AppointmentRepository(self.db)
        appointment = appointment_repo.get_by_id(appointment_id)
        
        if not appointment:
            return None

        # For user
        user_notification = self.create_notification(
            title="Qabul tasdiqlandi",
            message=f"Sizning Dr. {appointment.dentist.full_name} bilan qabulingiz tasdiqlandi. Sana: {appointment.appointment_date.strftime('%Y-%m-%d %H:%M')}",
            notification_type=NotificationTypeEnum.APPOINTMENT_CONFIRMED,
            target_type=NotificationTargetEnum.USER,
            user_id=appointment.user_id,
            appointment_id=appointment_id
        )

        # For dentist
        dentist_notification = self.create_notification(
            title="Yangi qabul",
            message=f"Yangi qabul: {appointment.patient_name} - {appointment.appointment_date.strftime('%Y-%m-%d %H:%M')}",
            notification_type=NotificationTypeEnum.APPOINTMENT_CONFIRMED,
            target_type=NotificationTargetEnum.DENTIST,
            dentist_id=appointment.dentist_id,
            appointment_id=appointment_id
        )

        return user_notification

    def create_payment_reminder(self, dentist_id: int, days_left: int) -> Notification:
        title = "To'lov eslatmasi"
        message = f"Sizning obuna muddatingiz {days_left} kundan keyin tugaydi. To'lovni amalga oshiring."
        
        return self.create_notification(
            title=title,
            message=message,
            notification_type=NotificationTypeEnum.PAYMENT_REMINDER,
            target_type=NotificationTargetEnum.DENTIST,
            dentist_id=dentist_id
        )

    def create_payment_success(self, payment_id: int) -> Notification:
        from app.core.repositories.payment_repository import PaymentRepository
        payment_repo = PaymentRepository(self.db)
        payment = payment_repo.get_by_id(payment_id)
        
        if not payment:
            return None

        title = "To'lov muvaffaqiyatli"
        message = f"Sizning {payment.amount:,.0f} UZS miqdoridagi to'lovingiz qabul qilindi. Obuna muddati: {payment.subscription_end_date.strftime('%Y-%m-%d')} gacha"
        
        return self.create_notification(
            title=title,
            message=message,
            notification_type=NotificationTypeEnum.PAYMENT_SUCCESS,
            target_type=NotificationTargetEnum.DENTIST,
            dentist_id=payment.dentist_id
        )

    def create_dentist_approval(self, dentist_id: int, approved: bool = True, reason: str = None) -> Notification:
        if approved:
            title = "Ariza qabul qilindi"
            message = "Tabriklaymiz! Sizning stomatolog sifatida ro'yxatdan o'tish arizangiz qabul qilindi."
            notification_type = NotificationTypeEnum.DENTIST_APPROVED
        else:
            title = "Ariza rad etildi"
            message = f"Afsuski, sizning arizangiz rad etildi. Sabab: {reason or 'Aniqlanmagan'}"
            notification_type = NotificationTypeEnum.DENTIST_REJECTED

        return self.create_notification(
            title=title,
            message=message,
            notification_type=notification_type,
            target_type=NotificationTargetEnum.DENTIST,
            dentist_id=dentist_id
        )

    def create_broadcast_notification(self, title: str, message: str, target_type: NotificationTargetEnum,
                                    admin_id: int, scheduled_at: datetime = None) -> Notification:
        return self.create_notification(
            title=title,
            message=message,
            notification_type=NotificationTypeEnum.BROADCAST,
            target_type=target_type,
            scheduled_at=scheduled_at,
            extra_data={"created_by_admin": admin_id}
        )

    def get_pending_notifications(self) -> List[Notification]:
        return self.repository.get_pending_notifications()

    def get_user_notifications(self, user_id: int) -> List[Notification]:
        return self.repository.get_by_user(user_id)

    def get_dentist_notifications(self, dentist_id: int) -> List[Notification]:
        return self.repository.get_by_dentist(dentist_id)

    def get_failed_notifications(self) -> List[Notification]:
        return self.repository.get_failed_notifications()

    def get_scheduled_notifications(self) -> List[Notification]:
        return self.repository.get_scheduled_notifications()

    def mark_as_sent(self, notification_id: int) -> Optional[Notification]:
        notification = self.get_by_id(notification_id)
        if notification:
            notification.mark_as_sent()
            self.db.commit()
            return notification
        return None

    def mark_as_delivered(self, notification_id: int) -> Optional[Notification]:
        notification = self.get_by_id(notification_id)
        if notification:
            notification.mark_as_delivered()
            self.db.commit()
            return notification
        return None

    def mark_as_failed(self, notification_id: int, error_message: str = None) -> Optional[Notification]:
        notification = self.get_by_id(notification_id)
        if notification:
            notification.mark_as_failed(error_message)
            self.db.commit()
            return notification
        return None

    def mark_as_read(self, notification_id: int) -> Optional[Notification]:
        notification = self.get_by_id(notification_id)
        if notification:
            notification.mark_as_read()
            self.db.commit()
            return notification
        return None

    def retry_failed_notification(self, notification_id: int) -> Optional[Notification]:
        notification = self.get_by_id(notification_id)
        if notification and notification.can_retry:
            notification.retry()
            self.db.commit()
            return notification
        return None

    def schedule_notification(self, notification_id: int, send_time: datetime) -> Optional[Notification]:
        notification = self.get_by_id(notification_id)
        if notification:
            notification.schedule(send_time)
            self.db.commit()
            return notification
        return None

    def get_unread_notifications(self, user_id: int = None, dentist_id: int = None) -> List[Notification]:
        return self.repository.get_unread_notifications(user_id, dentist_id)

    def mark_all_as_read(self, user_id: int = None, dentist_id: int = None):
        return self.repository.mark_notifications_as_read(user_id, dentist_id)

    def get_notification_statistics(self, days: int = 30) -> Dict[str, Any]:
        return self.repository.get_notification_statistics(days)

    def cleanup_old_notifications(self, days: int = 90):
        """Delete old notifications to keep database clean"""
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        old_notifications = self.db.query(Notification).filter(
            Notification.created_at < cutoff_date,
            Notification.status.in_([
                NotificationStatusEnum.DELIVERED,
                NotificationStatusEnum.READ,
                NotificationStatusEnum.FAILED
            ])
        ).all()

        count = len(old_notifications)
        for notification in old_notifications:
            self.db.delete(notification)

        self.db.commit()
        return count