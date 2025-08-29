from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from datetime import datetime
from .base_repository import BaseRepository
from app.core.models.notification import Notification, NotificationStatusEnum, NotificationTypeEnum

class NotificationRepository(BaseRepository[Notification]):
    def __init__(self, db: Session):
        super().__init__(db, Notification)

    def get_pending_notifications(self) -> List[Notification]:
        return self.db.query(Notification).filter(
            and_(
                Notification.status == NotificationStatusEnum.PENDING,
                or_(
                    Notification.scheduled_at.is_(None),
                    Notification.scheduled_at <= datetime.utcnow()
                ),
                Notification.is_deleted == False
            )
        ).order_by(Notification.created_at).all()

    def get_by_user(self, user_id: int) -> List[Notification]:
        return self.db.query(Notification).filter(
            and_(
                Notification.user_id == user_id,
                Notification.is_deleted == False
            )
        ).order_by(desc(Notification.created_at)).all()

    def get_by_dentist(self, dentist_id: int) -> List[Notification]:
        return self.db.query(Notification).filter(
            and_(
                Notification.dentist_id == dentist_id,
                Notification.is_deleted == False
            )
        ).order_by(desc(Notification.created_at)).all()

    def get_by_appointment(self, appointment_id: int) -> List[Notification]:
        return self.db.query(Notification).filter(
            and_(
                Notification.appointment_id == appointment_id,
                Notification.is_deleted == False
            )
        ).all()

    def get_failed_notifications(self) -> List[Notification]:
        return self.db.query(Notification).filter(
            and_(
                Notification.status == NotificationStatusEnum.FAILED,
                Notification.retry_count < Notification.max_retries,
                Notification.is_deleted == False
            )
        ).all()

    def get_scheduled_notifications(self) -> List[Notification]:
        return self.db.query(Notification).filter(
            and_(
                Notification.status == NotificationStatusEnum.PENDING,
                Notification.scheduled_at > datetime.utcnow(),
                Notification.is_deleted == False
            )
        ).order_by(Notification.scheduled_at).all()

    def get_notifications_by_type(self, notification_type: NotificationTypeEnum) -> List[Notification]:
        return self.db.query(Notification).filter(
            and_(
                Notification.notification_type == notification_type,
                Notification.is_deleted == False
            )
        ).order_by(desc(Notification.created_at)).all()

    def get_unread_notifications(self, user_id: int = None, dentist_id: int = None) -> List[Notification]:
        query = self.db.query(Notification).filter(
            and_(
                Notification.status.in_([
                    NotificationStatusEnum.SENT,
                    NotificationStatusEnum.DELIVERED
                ]),
                Notification.is_deleted == False
            )
        )

        if user_id:
            query = query.filter(Notification.user_id == user_id)
        elif dentist_id:
            query = query.filter(Notification.dentist_id == dentist_id)

        return query.order_by(desc(Notification.created_at)).all()

    def mark_notifications_as_read(self, user_id: int = None, dentist_id: int = None):
        query = self.db.query(Notification).filter(
            and_(
                Notification.status.in_([
                    NotificationStatusEnum.SENT,
                    NotificationStatusEnum.DELIVERED
                ]),
                Notification.is_deleted == False
            )
        )

        if user_id:
            query = query.filter(Notification.user_id == user_id)
        elif dentist_id:
            query = query.filter(Notification.dentist_id == dentist_id)

        notifications = query.all()
        for notification in notifications:
            notification.mark_as_read()

        self.db.commit()

    def get_notification_statistics(self, days: int = 30) -> dict:
        from datetime import timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)

        query = self.db.query(Notification).filter(
            and_(
                Notification.created_at >= cutoff_date,
                Notification.is_deleted == False
            )
        )

        total = query.count()
        sent = query.filter(Notification.status == NotificationStatusEnum.SENT).count()
        delivered = query.filter(Notification.status == NotificationStatusEnum.DELIVERED).count()
        failed = query.filter(Notification.status == NotificationStatusEnum.FAILED).count()
        read = query.filter(Notification.status == NotificationStatusEnum.READ).count()

        return {
            "total_notifications": total,
            "sent": sent,
            "delivered": delivered,
            "failed": failed,
            "read": read,
            "delivery_rate": (delivered / total * 100) if total > 0 else 0,
            "read_rate": (read / delivered * 100) if delivered > 0 else 0
        }