from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from .base_service import BaseService
from app.core.repositories.payment_repository import PaymentRepository
from app.core.models.payment import Payment, PaymentStatusEnum, PaymentMethodEnum, PaymentTypeEnum

class PaymentService(BaseService[Payment]):
    def __init__(self, db: Session):
        self.repository = PaymentRepository(db)
        super().__init__(db, self.repository)

    def create_payment(self, dentist_id: int, amount: float, payment_method: PaymentMethodEnum,
                      payment_type: PaymentTypeEnum = PaymentTypeEnum.SUBSCRIPTION,
                      subscription_months: int = 1, description: str = None) -> Payment:
        payment_data = {
            "dentist_id": dentist_id,
            "amount": amount,
            "payment_method": payment_method,
            "payment_type": payment_type,
            "subscription_months": subscription_months,
            "description": description,
            "status": PaymentStatusEnum.PENDING
        }
        return self.repository.create(payment_data)

    def get_dentist_payments(self, dentist_id: int) -> List[Payment]:
        return self.repository.get_by_dentist(dentist_id)

    def get_by_transaction_id(self, transaction_id: str) -> Optional[Payment]:
        return self.repository.get_by_external_transaction_id(transaction_id)

    def get_successful_payments(self, dentist_id: int = None) -> List[Payment]:
        return self.repository.get_successful_payments(dentist_id)

    def get_pending_payments(self) -> List[Payment]:
        return self.repository.get_pending_payments()

    def get_failed_payments(self, days: int = 7) -> List[Payment]:
        return self.repository.get_failed_payments(days)

    def complete_payment(self, payment_id: int, external_transaction_id: str = None,
                        gateway_response: Dict = None) -> Optional[Payment]:
        payment = self.get_by_id(payment_id)
        if payment and payment.status == PaymentStatusEnum.PENDING:
            payment.complete_payment()
            
            if external_transaction_id:
                payment.external_transaction_id = external_transaction_id
            if gateway_response:
                payment.gateway_response = gateway_response
                
            self.db.commit()
            
            # Update dentist subscription
            self._update_dentist_subscription(payment)
            
            return payment
        return None

    def fail_payment(self, payment_id: int, error_message: str = None, 
                    error_code: str = None) -> Optional[Payment]:
        payment = self.get_by_id(payment_id)
        if payment:
            payment.fail_payment(error_message, error_code)
            self.db.commit()
            return payment
        return None

    def cancel_payment(self, payment_id: int, reason: str = None) -> Optional[Payment]:
        payment = self.get_by_id(payment_id)
        if payment and payment.status in [PaymentStatusEnum.PENDING, PaymentStatusEnum.PROCESSING]:
            payment.cancel_payment(reason)
            self.db.commit()
            return payment
        return None

    def refund_payment(self, payment_id: int, amount: float = None, 
                      reason: str = None) -> Optional[Payment]:
        payment = self.get_by_id(payment_id)
        if payment and payment.status == PaymentStatusEnum.COMPLETED:
            payment.refund_payment(amount, reason)
            self.db.commit()
            return payment
        return None

    def get_active_subscriptions(self) -> List[Payment]:
        return self.repository.get_active_subscriptions()

    def get_expiring_subscriptions(self, days: int = 3) -> List[Payment]:
        return self.repository.get_expiring_subscriptions(days)

    def get_expired_subscriptions(self) -> List[Payment]:
        return self.repository.get_expired_subscriptions()

    def extend_subscription(self, payment_id: int, months: int = 1) -> Optional[Payment]:
        payment = self.get_by_id(payment_id)
        if payment:
            payment.extend_subscription(months)
            self.db.commit()
            
            # Update dentist subscription
            self._update_dentist_subscription(payment)
            
            return payment
        return None

    def get_dentist_active_subscription(self, dentist_id: int) -> Optional[Payment]:
        return self.repository.get_dentist_active_subscription(dentist_id)

    def is_dentist_subscription_active(self, dentist_id: int) -> bool:
        subscription = self.get_dentist_active_subscription(dentist_id)
        return subscription is not None and subscription.is_subscription_active

    def get_payment_statistics(self, days: int = 30) -> Dict[str, Any]:
        return self.repository.get_payment_statistics(days)

    def get_revenue_by_method(self, days: int = 30) -> Dict[str, Any]:
        return self.repository.get_revenue_by_method(days)

    def process_subscription_renewals(self):
        """Process automatic subscription renewals"""
        expiring_subscriptions = self.get_expiring_subscriptions(1)  # 1 day before expiry
        
        processed = 0
        for subscription in expiring_subscriptions:
            try:
                # Create new payment for renewal
                new_payment = self.create_payment(
                    dentist_id=subscription.dentist_id,
                    amount=subscription.amount,
                    payment_method=subscription.payment_method,
                    payment_type=PaymentTypeEnum.SUBSCRIPTION,
                    subscription_months=subscription.subscription_months,
                    description=f"Auto renewal for subscription {subscription.id}"
                )
                processed += 1
                
            except Exception as e:
                # Log error but continue processing
                continue
                
        return processed

    def deactivate_expired_subscriptions(self):
        """Deactivate dentists with expired subscriptions"""
        expired_subscriptions = self.get_expired_subscriptions()
        
        from app.core.repositories.dentist_repository import DentistRepository
        dentist_repo = DentistRepository(self.db)
        
        deactivated = 0
        for subscription in expired_subscriptions:
            try:
                dentist_repo.update(subscription.dentist_id, {
                    "status": "inactive",
                    "is_active": False
                })
                deactivated += 1
                
            except Exception as e:
                continue
                
        return deactivated

    def _update_dentist_subscription(self, payment: Payment):
        """Update dentist subscription status after successful payment"""
        if payment.status == PaymentStatusEnum.COMPLETED and payment.payment_type == PaymentTypeEnum.SUBSCRIPTION:
            from app.core.repositories.dentist_repository import DentistRepository
            dentist_repo = DentistRepository(self.db)
            
            dentist_repo.update(payment.dentist_id, {
                "subscription_end_date": payment.subscription_end_date,
                "last_payment_date": payment.paid_at,
                "status": "approved",
                "is_active": True
            })

    def generate_payment_report(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Generate detailed payment report for given date range"""
        payments = self.db.query(Payment).filter(
            Payment.created_at.between(start_date, end_date),
            Payment.is_deleted == False
        ).all()

        total_payments = len(payments)
        successful = len([p for p in payments if p.status == PaymentStatusEnum.COMPLETED])
        failed = len([p for p in payments if p.status == PaymentStatusEnum.FAILED])
        
        total_revenue = sum(p.amount for p in payments if p.status == PaymentStatusEnum.COMPLETED)
        
        # Revenue by method
        revenue_by_method = {}
        for payment in payments:
            if payment.status == PaymentStatusEnum.COMPLETED:
                method = payment.payment_method.value
                if method not in revenue_by_method:
                    revenue_by_method[method] = 0
                revenue_by_method[method] += payment.amount

        return {
            "period": {"start": start_date, "end": end_date},
            "total_payments": total_payments,
            "successful_payments": successful,
            "failed_payments": failed,
            "success_rate": (successful / total_payments * 100) if total_payments > 0 else 0,
            "total_revenue": total_revenue,
            "revenue_by_method": revenue_by_method,
            "average_payment": total_revenue / successful if successful > 0 else 0
        }