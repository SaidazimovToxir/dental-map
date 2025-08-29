from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime, timedelta
from app.core.utils.logger import get_logger

logger = get_logger(__name__)

class SchedulerService:
    def __init__(self):
        self.scheduler = BackgroundScheduler(timezone='Asia/Tashkent')
        self.jobs = {}

    def start(self):
        """Start the scheduler"""
        try:
            self.scheduler.start()
            logger.info("Scheduler started successfully")
            self._setup_default_jobs()
        except Exception as e:
            logger.error(f"Failed to start scheduler: {e}")

    def stop(self):
        """Stop the scheduler"""
        try:
            self.scheduler.shutdown(wait=False)
            logger.info("Scheduler stopped")
        except Exception as e:
            logger.error(f"Error stopping scheduler: {e}")

    def _setup_default_jobs(self):
        """Setup default scheduled jobs"""
        
        # Appointment reminders - every 5 minutes
        self.add_interval_job(
            func=self._send_appointment_reminders,
            minutes=5,
            job_id='appointment_reminders',
            name='Send Appointment Reminders'
        )

        # Process pending notifications - every 2 minutes
        self.add_interval_job(
            func=self._process_pending_notifications,
            minutes=2,
            job_id='pending_notifications',
            name='Process Pending Notifications'
        )

        # Check expired subscriptions - daily at 9 AM
        self.add_cron_job(
            func=self._check_expired_subscriptions,
            hour=9,
            minute=0,
            job_id='expired_subscriptions',
            name='Check Expired Subscriptions'
        )

        # Send payment reminders - daily at 10 AM
        self.add_cron_job(
            func=self._send_payment_reminders,
            hour=10,
            minute=0,
            job_id='payment_reminders',
            name='Send Payment Reminders'
        )

        # Daily statistics - daily at 23:30
        self.add_cron_job(
            func=self._send_daily_statistics,
            hour=23,
            minute=30,
            job_id='daily_statistics',
            name='Send Daily Statistics'
        )

        # Clean old notifications - weekly on Sunday at 2 AM
        self.add_cron_job(
            func=self._cleanup_old_notifications,
            day_of_week='sun',
            hour=2,
            minute=0,
            job_id='cleanup_notifications',
            name='Cleanup Old Notifications'
        )

        # Retry failed notifications - every 10 minutes
        self.add_interval_job(
            func=self._retry_failed_notifications,
            minutes=10,
            job_id='retry_failed_notifications',
            name='Retry Failed Notifications'
        )

    def add_interval_job(self, func, seconds=None, minutes=None, hours=None, 
                        job_id=None, name=None, **kwargs):
        """Add interval-based job"""
        try:
            job = self.scheduler.add_job(
                func=func,
                trigger=IntervalTrigger(
                    seconds=seconds,
                    minutes=minutes,
                    hours=hours
                ),
                id=job_id,
                name=name,
                replace_existing=True,
                **kwargs
            )
            
            if job_id:
                self.jobs[job_id] = job
                
            logger.info(f"Added interval job: {name or func.__name__}")
            return job
            
        except Exception as e:
            logger.error(f"Failed to add interval job {name}: {e}")
            return None

    def add_cron_job(self, func, year=None, month=None, day=None, week=None,
                    day_of_week=None, hour=None, minute=None, second=None,
                    job_id=None, name=None, **kwargs):
        """Add cron-based job"""
        try:
            job = self.scheduler.add_job(
                func=func,
                trigger=CronTrigger(
                    year=year,
                    month=month,
                    day=day,
                    week=week,
                    day_of_week=day_of_week,
                    hour=hour,
                    minute=minute,
                    second=second,
                    timezone='Asia/Tashkent'
                ),
                id=job_id,
                name=name,
                replace_existing=True,
                **kwargs
            )
            
            if job_id:
                self.jobs[job_id] = job
                
            logger.info(f"Added cron job: {name or func.__name__}")
            return job
            
        except Exception as e:
            logger.error(f"Failed to add cron job {name}: {e}")
            return None

    def add_one_time_job(self, func, run_date, job_id=None, name=None, **kwargs):
        """Add one-time job"""
        try:
            job = self.scheduler.add_job(
                func=func,
                trigger='date',
                run_date=run_date,
                id=job_id,
                name=name,
                replace_existing=True,
                **kwargs
            )
            
            if job_id:
                self.jobs[job_id] = job
                
            logger.info(f"Added one-time job: {name or func.__name__} at {run_date}")
            return job
            
        except Exception as e:
            logger.error(f"Failed to add one-time job {name}: {e}")
            return None

    def remove_job(self, job_id: str):
        """Remove job by ID"""
        try:
            self.scheduler.remove_job(job_id)
            if job_id in self.jobs:
                del self.jobs[job_id]
            logger.info(f"Removed job: {job_id}")
        except Exception as e:
            logger.error(f"Failed to remove job {job_id}: {e}")

    def pause_job(self, job_id: str):
        """Pause job"""
        try:
            self.scheduler.pause_job(job_id)
            logger.info(f"Paused job: {job_id}")
        except Exception as e:
            logger.error(f"Failed to pause job {job_id}: {e}")

    def resume_job(self, job_id: str):
        """Resume job"""
        try:
            self.scheduler.resume_job(job_id)
            logger.info(f"Resumed job: {job_id}")
        except Exception as e:
            logger.error(f"Failed to resume job {job_id}: {e}")

    def get_jobs(self):
        """Get all jobs"""
        return self.scheduler.get_jobs()

    def _send_appointment_reminders(self):
        """Send appointment reminders"""
        try:
            from app.config.database import get_db_session
            from app.core.services.appointment_service import AppointmentService
            from app.core.services.notification_service import NotificationService
            
            with get_db_session() as db:
                appointment_service = AppointmentService(db)
                notification_service = NotificationService(db)
                
                # 24 hour reminders
                appointments_24h = appointment_service.get_appointments_needing_24h_reminder()
                for appointment in appointments_24h:
                    notification_service.create_appointment_reminder(appointment.id, "24h")
                    appointment_service.mark_reminder_sent(appointment.id, "24h")
                    logger.info(f"Sent 24h reminder for appointment {appointment.id}")
                
                # 1 hour reminders
                appointments_1h = appointment_service.get_appointments_needing_1h_reminder()
                for appointment in appointments_1h:
                    notification_service.create_appointment_reminder(appointment.id, "1h")
                    appointment_service.mark_reminder_sent(appointment.id, "1h")
                    logger.info(f"Sent 1h reminder for appointment {appointment.id}")
                    
        except Exception as e:
            logger.error(f"Error sending appointment reminders: {e}")

    def _process_pending_notifications(self):
        """Process pending notifications"""
        try:
            from app.config.database import get_db_session
            from app.core.services.notification_service import NotificationService
            from .notification_sender import send_telegram_notification
            
            with get_db_session() as db:
                notification_service = NotificationService(db)
                
                pending_notifications = notification_service.get_pending_notifications()
                
                for notification in pending_notifications[:50]:  # Process max 50 at a time
                    success = send_telegram_notification(notification)
                    
                    if success:
                        notification_service.mark_as_sent(notification.id)
                    else:
                        notification_service.mark_as_failed(notification.id, "Failed to send telegram message")
                        
        except Exception as e:
            logger.error(f"Error processing pending notifications: {e}")

    def _check_expired_subscriptions(self):
        """Check and deactivate expired subscriptions"""
        try:
            from app.config.database import get_db_session
            from app.core.services.payment_service import PaymentService
            
            with get_db_session() as db:
                payment_service = PaymentService(db)
                
                deactivated = payment_service.deactivate_expired_subscriptions()
                logger.info(f"Deactivated {deactivated} expired subscriptions")
                
        except Exception as e:
            logger.error(f"Error checking expired subscriptions: {e}")

    def _send_payment_reminders(self):
        """Send payment reminders for expiring subscriptions"""
        try:
            from app.config.database import get_db_session
            from app.core.services.payment_service import PaymentService
            from app.core.services.notification_service import NotificationService
            
            with get_db_session() as db:
                payment_service = PaymentService(db)
                notification_service = NotificationService(db)
                
                expiring_subscriptions = payment_service.get_expiring_subscriptions(3)
                
                for subscription in expiring_subscriptions:
                    days_left = subscription.days_until_expiry
                    notification_service.create_payment_reminder(subscription.dentist_id, days_left)
                    logger.info(f"Sent payment reminder for dentist {subscription.dentist_id}")
                    
        except Exception as e:
            logger.error(f"Error sending payment reminders: {e}")

    def _send_daily_statistics(self):
        """Send daily statistics to monitoring group"""
        try:
            from app.config.database import get_db_session
            from app.core.services.user_service import UserService
            from app.core.services.dentist_service import DentistService
            from app.core.services.appointment_service import AppointmentService
            from app.config.bot_config import notify_daily_stats
            
            with get_db_session() as db:
                user_service = UserService(db)
                dentist_service = DentistService(db)
                appointment_service = AppointmentService(db)
                
                user_stats = user_service.get_user_statistics()
                dentist_stats = dentist_service.get_dentist_statistics()
                appointment_stats = appointment_service.get_appointment_statistics()
                
                notify_daily_stats(
                    users_count=user_stats['total_users'],
                    dentists_count=dentist_stats['approved_dentists'],
                    appointments_count=appointment_stats['total']
                )
                
        except Exception as e:
            logger.error(f"Error sending daily statistics: {e}")

    def _cleanup_old_notifications(self):
        """Cleanup old notifications"""
        try:
            from app.config.database import get_db_session
            from app.core.services.notification_service import NotificationService
            
            with get_db_session() as db:
                notification_service = NotificationService(db)
                
                cleaned_count = notification_service.cleanup_old_notifications(90)
                logger.info(f"Cleaned up {cleaned_count} old notifications")
                
        except Exception as e:
            logger.error(f"Error cleaning up notifications: {e}")

    def _retry_failed_notifications(self):
        """Retry failed notifications"""
        try:
            from app.config.database import get_db_session
            from app.core.services.notification_service import NotificationService
            from .notification_sender import send_telegram_notification
            
            with get_db_session() as db:
                notification_service = NotificationService(db)
                
                failed_notifications = notification_service.get_failed_notifications()
                
                for notification in failed_notifications[:20]:  # Retry max 20 at a time
                    success = send_telegram_notification(notification)
                    
                    if success:
                        notification_service.mark_as_sent(notification.id)
                        logger.info(f"Successfully retried notification {notification.id}")
                    else:
                        notification_service.mark_as_failed(notification.id, "Retry failed")
                        
        except Exception as e:
            logger.error(f"Error retrying failed notifications: {e}")

    # Public methods for scheduling specific tasks
    def schedule_appointment_reminder(self, appointment_id: int, reminder_time: datetime, reminder_type: str):
        """Schedule specific appointment reminder"""
        job_id = f"reminder_{appointment_id}_{reminder_type}"
        
        def send_reminder():
            try:
                from app.config.database import get_db_session
                from app.core.services.notification_service import NotificationService
                
                with get_db_session() as db:
                    notification_service = NotificationService(db)
                    notification_service.create_appointment_reminder(appointment_id, reminder_type)
                    
            except Exception as e:
                logger.error(f"Error sending scheduled reminder: {e}")
        
        return self.add_one_time_job(
            func=send_reminder,
            run_date=reminder_time,
            job_id=job_id,
            name=f"Appointment {appointment_id} {reminder_type} reminder"
        )

    def schedule_payment_reminder(self, dentist_id: int, reminder_time: datetime):
        """Schedule payment reminder"""
        job_id = f"payment_reminder_{dentist_id}_{reminder_time.strftime('%Y%m%d')}"
        
        def send_payment_reminder():
            try:
                from app.config.database import get_db_session
                from app.core.services.notification_service import NotificationService
                
                with get_db_session() as db:
                    notification_service = NotificationService(db)
                    notification_service.create_payment_reminder(dentist_id, 1)  # 1 day left
                    
            except Exception as e:
                logger.error(f"Error sending scheduled payment reminder: {e}")
        
        return self.add_one_time_job(
            func=send_payment_reminder,
            run_date=reminder_time,
            job_id=job_id,
            name=f"Payment reminder for dentist {dentist_id}"
        )

    def cancel_appointment_reminders(self, appointment_id: int):
        """Cancel all reminders for an appointment"""
        reminder_types = ["24h", "1h"]
        
        for reminder_type in reminder_types:
            job_id = f"reminder_{appointment_id}_{reminder_type}"
            try:
                self.remove_job(job_id)
            except:
                pass  # Job might not exist

# Global scheduler instance
scheduler_service = SchedulerService()

def setup_scheduler():
    """Setup and start scheduler"""
    scheduler_service.start()
    return scheduler_service

def shutdown_scheduler():
    """Shutdown scheduler"""
    scheduler_service.stop()