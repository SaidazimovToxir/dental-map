from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc, func
from datetime import datetime, timedelta
from .base_repository import BaseRepository
from app.core.models.payment import Payment, PaymentStatusEnum, PaymentMethodEnum

class PaymentRepository(BaseRepository[Payment]):
    def __init__(self, db: Session):
        super().__init__(db, Payment)

    def get_by_dentist(self, dentist_id: int) -> List[Payment]:
        return self.db.query(Payment).filter(
            and_(Payment.dentist_id == dentist_id, Payment.is_deleted == False)
        ).order_by(desc(Payment.created_at)).all()

    def get_by_external_transaction_id(self, transaction_id: str) -> Optional[Payment]:
        return self.db.query(Payment).filter(
            and_(
                Payment.external_transaction_id == transaction_id,
                Payment.is_deleted == False
            )
        ).first()

    def get_successful_payments(self, dentist_id: int = None) -> List[Payment]:
        query = self.db.query(Payment).filter(
            and_(
                Payment.status == PaymentStatusEnum.COMPLETED,
                Payment.is_deleted == False
            )
        )
        
        if dentist_id:
            query = query.filter(Payment.dentist_id == dentist_id)
            
        return query.order_by(desc(Payment.paid_at)).all()

    def get_pending_payments(self) -> List[Payment]:
        return self.db.query(Payment).filter(
            and_(
                Payment.status == PaymentStatusEnum.PENDING,
                Payment.is_deleted == False
            )
        ).all()

    def get_failed_payments(self, days: int = 7) -> List[Payment]:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        return self.db.query(Payment).filter(
            and_(
                Payment.status == PaymentStatusEnum.FAILED,
                Payment.failed_at >= cutoff_date,
                Payment.is_deleted == False
            )
        ).order_by(desc(Payment.failed_at)).all()

    def get_active_subscriptions(self) -> List[Payment]:
        return self.db.query(Payment).filter(
            and_(
                Payment.status == PaymentStatusEnum.COMPLETED,
                Payment.subscription_end_date > datetime.utcnow(),
                Payment.is_deleted == False
            )
        ).all()

    def get_expiring_subscriptions(self, days: int = 3) -> List[Payment]:
        end_date = datetime.utcnow() + timedelta(days=days)
        
        return self.db.query(Payment).filter(
            and_(
                Payment.status == PaymentStatusEnum.COMPLETED,
                Payment.subscription_end_date <= end_date,
                Payment.subscription_end_date > datetime.utcnow(),
                Payment.is_deleted == False
            )
        ).all()

    def get_expired_subscriptions(self) -> List[Payment]:
        return self.db.query(Payment).filter(
            and_(
                Payment.status == PaymentStatusEnum.COMPLETED,
                Payment.subscription_end_date <= datetime.utcnow(),
                Payment.is_deleted == False
            )
        ).all()

    def get_payment_statistics(self, days: int = 30) -> dict:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        query = self.db.query(Payment).filter(
            and_(
                Payment.created_at >= cutoff_date,
                Payment.is_deleted == False
            )
        )

        total = query.count()
        completed = query.filter(Payment.status == PaymentStatusEnum.COMPLETED).count()
        failed = query.filter(Payment.status == PaymentStatusEnum.FAILED).count()
        pending = query.filter(Payment.status == PaymentStatusEnum.PENDING).count()

        total_amount = query.filter(Payment.status == PaymentStatusEnum.COMPLETED).with_entities(
            func.sum(Payment.amount)
        ).scalar() or 0

        return {
            "total_payments": total,
            "successful_payments": completed,
            "failed_payments": failed,
            "pending_payments": pending,
            "success_rate": (completed / total * 100) if total > 0 else 0,
            "total_revenue": float(total_amount)
        }

    def get_revenue_by_method(self, days: int = 30) -> dict:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        results = self.db.query(
            Payment.payment_method,
            func.sum(Payment.amount).label('total'),
            func.count(Payment.id).label('count')
        ).filter(
            and_(
                Payment.status == PaymentStatusEnum.COMPLETED,
                Payment.created_at >= cutoff_date,
                Payment.is_deleted == False
            )
        ).group_by(Payment.payment_method).all()

        revenue_by_method = {}
        for result in results:
            revenue_by_method[result.payment_method.value] = {
                "total_amount": float(result.total),
                "transaction_count": result.count
            }

        return revenue_by_method

    def get_dentist_active_subscription(self, dentist_id: int) -> Optional[Payment]:
        return self.db.query(Payment).filter(
            and_(
                Payment.dentist_id == dentist_id,
                Payment.status == PaymentStatusEnum.COMPLETED,
                Payment.subscription_end_date > datetime.utcnow(),
                Payment.is_deleted == False
            )
        ).first()