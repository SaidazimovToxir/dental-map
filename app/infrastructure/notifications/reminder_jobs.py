from datetime import datetime, timedelta
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.date import DateTrigger
from app.config.database import get_db_session
from app.core.services import AppointmentService, NotificationService, DentistService
from app.core.models.appointment import AppointmentStatusEnum
from app.core.utils.logger import get_logger
from app.config.bot_config import bot

logger = get_logger(__name__)
scheduler = AsyncIOScheduler()


class ReminderJobs:
    def __init__(self):
        self.scheduler = scheduler

    def start_scheduler(self):
        try:
            if not self.scheduler.running:
                self.scheduler.start()
                logger.info("Reminder scheduler started")
                
                # Schedule recurring jobs
                self._schedule_recurring_jobs()
                
        except Exception as e:
            logger.error(f"Failed to start scheduler: {e}")

    def stop_scheduler(self):
        try:
            if self.scheduler.running:
                self.scheduler.shutdown()
                logger.info("Reminder scheduler stopped")
        except Exception as e:
            logger.error(f"Failed to stop scheduler: {e}")

    def schedule_appointment_reminders(self, appointment_id: int):
        try:
            with get_db_session() as db:
                appointment_service = AppointmentService(db)
                appointment = appointment_service.get_by_id(appointment_id)
                
                if not appointment or appointment.status != AppointmentStatusEnum.CONFIRMED:
                    return
                
                # 24 hour reminder
                reminder_24h = appointment.appointment_date - timedelta(hours=24)
                if reminder_24h > datetime.now():
                    self.scheduler.add_job(
                        func=self._send_24h_reminder,
                        trigger=DateTrigger(run_date=reminder_24h),
                        args=[appointment_id],
                        id=f"reminder_24h_{appointment_id}",
                        replace_existing=True
                    )
                
                # 1 hour reminder
                reminder_1h = appointment.appointment_date - timedelta(hours=1)
                if reminder_1h > datetime.now():
                    self.scheduler.add_job(
                        func=self._send_1h_reminder,
                        trigger=DateTrigger(run_date=reminder_1h),
                        args=[appointment_id],
                        id=f"reminder_1h_{appointment_id}",
                        replace_existing=True
                    )
                
                logger.info(f"Reminders scheduled for appointment {appointment_id}")
                
        except Exception as e:
            logger.error(f"Failed to schedule reminders for appointment {appointment_id}: {e}")

    def cancel_appointment_reminders(self, appointment_id: int):
        try:
            reminder_jobs = [
                f"reminder_24h_{appointment_id}",
                f"reminder_1h_{appointment_id}"
            ]
            
            for job_id in reminder_jobs:
                try:
                    self.scheduler.remove_job(job_id)
                except:
                    pass
            
            logger.info(f"Reminders cancelled for appointment {appointment_id}")
            
        except Exception as e:
            logger.error(f"Failed to cancel reminders for appointment {appointment_id}: {e}")

    def schedule_payment_reminder(self, dentist_id: int, days_before_expiry: int = 3):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_id(dentist_id)
                
                if not dentist or not dentist.subscription_end_date:
                    return
                
                reminder_date = dentist.subscription_end_date - timedelta(days=days_before_expiry)
                
                if reminder_date > datetime.now():
                    self.scheduler.add_job(
                        func=self._send_payment_reminder,
                        trigger=DateTrigger(run_date=reminder_date),
                        args=[dentist_id],
                        id=f"payment_reminder_{dentist_id}",
                        replace_existing=True
                    )
                
                logger.info(f"Payment reminder scheduled for dentist {dentist_id}")
                
        except Exception as e:
            logger.error(f"Failed to schedule payment reminder: {e}")

    def _schedule_recurring_jobs(self):
        # Daily cleanup job at 2 AM
        self.scheduler.add_job(
            func=self._daily_cleanup,
            trigger='cron',
            hour=2,
            minute=0,
            id='daily_cleanup',
            replace_existing=True
        )
        
        # Weekly statistics job on Monday at 9 AM
        self.scheduler.add_job(
            func=self._weekly_statistics,
            trigger='cron',
            day_of_week='mon',
            hour=9,
            minute=0,
            id='weekly_stats',
            replace_existing=True
        )
        
        # Monthly subscription check on 1st at 10 AM
        self.scheduler.add_job(
            func=self._monthly_subscription_check,
            trigger='cron',
            day=1,
            hour=10,
            minute=0,
            id='monthly_subscription_check',
            replace_existing=True
        )

    async def _send_24h_reminder(self, appointment_id: int):
        try:
            with get_db_session() as db:
                appointment_service = AppointmentService(db)
                appointment = appointment_service.get_by_id(appointment_id)
                
                if not appointment or appointment.status != AppointmentStatusEnum.CONFIRMED:
                    return
                
                user_lang = appointment.user.language or 'uz'
                
                if user_lang == 'uz':
                    message = f"""⏰ <b>Qabul eslatmasi</b>

Sizning qabulingiz ertaga:

🦷 <b>Stomatolog:</b> Dr. {appointment.dentist.full_name}
📅 <b>Sana:</b> {appointment.appointment_date.strftime('%d.%m.%Y %H:%M')}
🏥 <b>Klinika:</b> {appointment.dentist.clinic_name}
📍 <b>Manzil:</b> {appointment.dentist.clinic_address}

Iltimos, vaqtida tashrif buyuring!"""
                else:
                    message = f"""⏰ <b>Напоминание о записи</b>

Ваша запись завтра:

🦷 <b>Стоматолог:</b> Dr. {appointment.dentist.full_name}
📅 <b>Дата:</b> {appointment.appointment_date.strftime('%d.%m.%Y %H:%M')}
🏥 <b>Клиника:</b> {appointment.dentist.clinic_name}
📍 <b>Адрес:</b> {appointment.dentist.clinic_address}

Пожалуйста, приходите вовремя!"""
                
                await bot.send_message(appointment.user.telegram_id, message, parse_mode='HTML')
                logger.info(f"24h reminder sent for appointment {appointment_id}")
                
        except Exception as e:
            logger.error(f"Failed to send 24h reminder for appointment {appointment_id}: {e}")

    async def _send_1h_reminder(self, appointment_id: int):
        try:
            with get_db_session() as db:
                appointment_service = AppointmentService(db)
                appointment = appointment_service.get_by_id(appointment_id)
                
                if not appointment or appointment.status != AppointmentStatusEnum.CONFIRMED:
                    return
                
                user_lang = appointment.user.language or 'uz'
                
                if user_lang == 'uz':
                    message = f"""🔔 <b>Qabul 1 soatda!</b>

Sizning qabulingiz 1 soat ichida:

🦷 Dr. {appointment.dentist.full_name}
📅 {appointment.appointment_date.strftime('%H:%M')}
📍 {appointment.dentist.clinic_name}

Hoziroq yo'lga chiqish vaqti!"""
                else:
                    message = f"""🔔 <b>Запись через 1 час!</b>

Ваша запись через 1 час:

🦷 Dr. {appointment.dentist.full_name}
📅 {appointment.appointment_date.strftime('%H:%M')}
📍 {appointment.dentist.clinic_name}

Пора отправляться!"""
                
                await bot.send_message(appointment.user.telegram_id, message, parse_mode='HTML')
                logger.info(f"1h reminder sent for appointment {appointment_id}")
                
        except Exception as e:
            logger.error(f"Failed to send 1h reminder for appointment {appointment_id}: {e}")

    async def _send_payment_reminder(self, dentist_id: int):
        try:
            with get_db_session() as db:
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_id(dentist_id)
                
                if not dentist:
                    return
                
                message = f"""💰 <b>To'lov eslatmasi</b>

Hurmatli Dr. {dentist.full_name}!

Sizning obunangiz {dentist.subscription_end_date.strftime('%d.%m.%Y')} da tugaydi.

Xizmatlardan uzluksiz foydalanish uchun to'lovni amalga oshiring."""
                
                await bot.send_message(dentist.telegram_id, message, parse_mode='HTML')
                logger.info(f"Payment reminder sent to dentist {dentist_id}")
                
        except Exception as e:
            logger.error(f"Failed to send payment reminder to dentist {dentist_id}: {e}")

    async def _daily_cleanup(self):
        try:
            logger.info("Starting daily cleanup")
            
            with get_db_session() as db:
                # Clean up expired appointments
                appointment_service = AppointmentService(db)
                expired_count = appointment_service.cleanup_expired_appointments()
                
                logger.info(f"Daily cleanup completed. Expired appointments: {expired_count}")
                
        except Exception as e:
            logger.error(f"Daily cleanup failed: {e}")

    async def _weekly_statistics(self):
        try:
            logger.info("Generating weekly statistics")
            
            # Send statistics to admins
            # Implementation would depend on admin notification system
            
        except Exception as e:
            logger.error(f"Weekly statistics generation failed: {e}")

    async def _monthly_subscription_check(self):
        try:
            logger.info("Starting monthly subscription check")
            
            with get_db_session() as db:
                dentist_service = DentistService(db)
                expired_dentists = dentist_service.get_expired_subscriptions()
                
                for dentist in expired_dentists:
                    # Deactivate expired subscriptions
                    dentist_service.deactivate_subscription(dentist.id)
                    
                    # Notify dentist
                    message = f"""❌ <b>Obuna tugadi</b>

Hurmatli Dr. {dentist.full_name}!

Sizning obunangiz tugagan. Xizmatlardan foydalanishni davom ettirish uchun to'lovni yangilang."""
                    
                    await bot.send_message(dentist.telegram_id, message, parse_mode='HTML')
                
                logger.info(f"Subscription check completed. Expired subscriptions: {len(expired_dentists)}")
                
        except Exception as e:
            logger.error(f"Monthly subscription check failed: {e}")


reminder_jobs = ReminderJobs()