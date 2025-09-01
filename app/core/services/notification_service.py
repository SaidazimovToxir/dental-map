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

    # app/core/services/notification_service.py ga qo'shish yoki o'zgartirish

    def notify_admins_new_dentist(self, dentist) -> List[Notification]:
        """Har bir adminga alohida notification yaratish va yuborish"""
        try:
            from app.core.repositories.admin_repository import AdminRepository
            
            admin_repo = AdminRepository(self.db)
            active_admins = admin_repo.get_active_admins()
            
            notifications = []
            
            # Har bir adminga individual notification yaratish
            for admin in active_admins:
                # Adminning manage_dentists ruxsati tekshirish
                if hasattr(admin, 'can_manage_dentists') and admin.can_manage_dentists:
                    title = "Yangi stomatolog arizasi"
                    message = (
                        f"🦷 Yangi stomatolog ro'yxatdan o'tdi:\n\n"
                        f"👨‍⚕️ Ism: {dentist.full_name}\n"
                        f"🏥 Klinika: {dentist.clinic_name}\n"
                        f"📞 Telefon: {dentist.phone_number}\n"
                        f"🆔 ID: {dentist.id}\n\n"
                        f"Admin panelidan tasdiqlash yoki rad etish mumkin.\n\n"
                        f"Tasdiqlash: /admin_approve_{dentist.id}\n"
                        f"Rad etish: /admin_reject_{dentist.id}"
                    )
                    
                    notification = self.create_notification(
                        title=title,
                        message=message,
                        notification_type=NotificationTypeEnum.SYSTEM,
                        target_type=NotificationTargetEnum.ADMIN,
                        extra_data={
                            "dentist_id": dentist.id,
                            "admin_id": admin.id,  # ❗ Bu muhim: specific admin ID
                            "action_required": "dentist_approval",
                            "buttons": [
                                {
                                    "text": "✅ Tasdiqlash",
                                    "callback_data": f"admin_approve_{dentist.id}"
                                },
                                {
                                    "text": "❌ Rad etish", 
                                    "callback_data": f"admin_reject_{dentist.id}"
                                }
                            ]
                        },
                        language=admin.language if hasattr(admin, 'language') else "uz"
                    )
                    
                    notifications.append(notification)
            
            # Agar hech qanday admin manage_dentists ga ega bo'lmasa, barcha adminlarga yuborish
            if not notifications:
                for admin in active_admins:
                    title = "Yangi stomatolog arizasi"
                    message = (
                        f"🦷 Yangi stomatolog ro'yxatdan o'tdi:\n\n"
                        f"👨‍⚕️ Ism: {dentist.full_name}\n"
                        f"🏥 Klinika: {dentist.clinic_name}\n"
                        f"📞 Telefon: {dentist.phone_number}\n"
                        f"🆔 ID: {dentist.id}\n\n"
                        f"Tasdiqlash kerak."
                    )
                    
                    notification = self.create_notification(
                        title=title,
                        message=message,
                        notification_type=NotificationTypeEnum.SYSTEM,
                        target_type=NotificationTargetEnum.ADMIN,
                        extra_data={
                            "dentist_id": dentist.id,
                            "admin_id": admin.id,  # ❗ Bu muhim: specific admin ID
                            "action_required": "dentist_approval"
                        },
                        language=admin.language if hasattr(admin, 'language') else "uz"
                    )
                    
                    notifications.append(notification)
            
            return notifications
        
        except Exception as e:
            from app.config.bot_config import logger
            logger.error(f"Error notifying admins about new dentist: {e}")
            return []

    # Qo'shimcha: Faqat bitta adminga notification yuborish
    def notify_specific_admin(self, admin_id: int, title: str, message: str, 
                            extra_data: dict = None) -> Notification:
        """Specific adminga notification yuborish"""
        return self.create_notification(
            title=title,
            message=message,
            notification_type=NotificationTypeEnum.SYSTEM,
            target_type=NotificationTargetEnum.ADMIN,
            extra_data={
                "admin_id": admin_id,  # ❗ Specific admin ID
                **(extra_data or {})
            },
            language="uz"
        )

        # app/core/services/notification_service.py ga quyidagi funksiyalarni qo'shing

    # app/core/services/notification_service.py ga quyidagi funksiyalarni qo'shing
# (import qismini ham tekshiring, NotificationTypeEnum va NotificationTargetEnum import qilingan bo'lishi kerak)

    def send_instant_admin_notification(self, admin_id: int, title: str, message: str):
        """Darhol admin ga notification yuborish (scheduler kutmasdan)"""
        try:
            from app.infrastructure.notifications.notification_sender import send_telegram_notification
            from app.core.models.notification import NotificationTypeEnum, NotificationTargetEnum
            
            # Notification yaratish
            notification = self.create_notification(
                title=title,
                message=message,
                notification_type=NotificationTypeEnum.SYSTEM,
                target_type=NotificationTargetEnum.ADMIN,
                extra_data={"admin_id": admin_id},
                language="uz"
            )
            
            # Darhol yuborish
            success = send_telegram_notification(notification)
            
            if success:
                self.mark_as_sent(notification.id)
            else:
                self.mark_as_failed(notification.id, "Failed to send instant notification")
                
            return success
            
        except Exception as e:
            from app.core.utils.logger import get_logger
            logger = get_logger(__name__)
            logger.error(f"Error sending instant admin notification: {e}")
            return False

    def refresh_notification(self, notification_id: int):
        """Notification ni database dan qayta yuklash"""
        try:
            return self.get_by_id(notification_id)
        except Exception as e:
            from app.core.utils.logger import get_logger
            logger = get_logger(__name__)
            logger.error(f"Error refreshing notification {notification_id}: {e}")
            return None

    def check_notification_status(self, notification_id: int) -> str:
        """Notification holati ni tekshirish"""
        try:
            notification = self.get_by_id(notification_id)
            return notification.status.value if notification else "not_found"
        except Exception as e:
            from app.core.utils.logger import get_logger
            logger = get_logger(__name__)
            logger.error(f"Error checking notification status {notification_id}: {e}")
            return "error"

    def notify_admins_new_dentist(self, dentist) -> list:
        """Adminlarga yangi doktor haqida notification yuborish"""
        try:
            from app.core.repositories.admin_repository import AdminRepository
            from app.core.models.notification import NotificationTypeEnum, NotificationTargetEnum
            
            admin_repo = AdminRepository(self.db)
            active_admins = admin_repo.get_active_admins()
            
            notifications = []
            
            for admin in active_admins:
                # Admin permission tekshirish
                has_permission = (
                    hasattr(admin, 'can_manage_dentists') and admin.can_manage_dentists
                ) or admin.is_super_admin
                
                if has_permission:
                    title = "Yangi stomatolog arizasi"
                    message = (
                        f"🦷 Yangi stomatolog ro'yxatdan o'tdi:\n\n"
                        f"👨‍⚕️ Ism: {dentist.full_name}\n"
                        f"🏥 Klinika: {dentist.clinic_name}\n"
                        f"📞 Telefon: {dentist.phone_number}\n"
                        f"🆔 ID: {dentist.id}\n\n"
                        f"Admin panelidan tasdiqlash yoki rad etish mumkin.\n\n"
                        f"Tasdiqlash: /admin_approve_{dentist.id}\n"
                        f"Rad etish: /admin_reject_{dentist.id}"
                    )
                    
                    notification = self.create_notification(
                        title=title,
                        message=message,
                        notification_type=NotificationTypeEnum.SYSTEM,
                        target_type=NotificationTargetEnum.ADMIN,
                        extra_data={
                            "dentist_id": dentist.id,
                            "admin_id": admin.id,
                            "action_required": "dentist_approval",
                            "buttons": [
                                {"text": "✅ Tasdiqlash", "callback_data": f"admin_approve_{dentist.id}"},
                                {"text": "❌ Rad etish", "callback_data": f"admin_reject_{dentist.id}"}
                            ]
                        },
                        language=getattr(admin, 'language', 'uz')
                    )
                    
                    notifications.append(notification)
            
            # Fallback: Agar permission bor admin yo'q bo'lsa
            if not notifications:
                for admin in active_admins:
                    notification = self.create_notification(
                        title="Yangi stomatolog arizasi",
                        message=(
                            f"🦷 Yangi stomatolog: {dentist.full_name}\n"
                            f"🏥 Klinika: {dentist.clinic_name}\n"
                            f"🆔 ID: {dentist.id}\n\n"
                            f"Tekshiring."
                        ),
                        notification_type=NotificationTypeEnum.SYSTEM,
                        target_type=NotificationTargetEnum.ADMIN,
                        extra_data={"dentist_id": dentist.id, "admin_id": admin.id},
                        language=getattr(admin, 'language', 'uz')
                    )
                    notifications.append(notification)
            
            return notifications
            
        except Exception as e:
            from app.core.utils.logger import get_logger
            logger = get_logger(__name__)
            logger.error(f"Error notifying admins about new dentist: {e}")
            return []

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