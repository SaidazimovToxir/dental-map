from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc, func
from .base_repository import BaseRepository
from app.core.models.review import Review

class ReviewRepository(BaseRepository[Review]):
    def __init__(self, db: Session):
        super().__init__(db, Review)

    def get_by_dentist(self, dentist_id: int) -> List[Review]:
        return self.db.query(Review).filter(
            and_(
                Review.dentist_id == dentist_id,
                Review.is_approved == True,
                Review.is_deleted == False
            )
        ).order_by(desc(Review.created_at)).all()

    def get_by_user(self, user_id: int) -> List[Review]:
        return self.db.query(Review).filter(
            and_(Review.user_id == user_id, Review.is_deleted == False)
        ).order_by(desc(Review.created_at)).all()

    def get_by_appointment(self, appointment_id: int) -> Optional[Review]:
        return self.db.query(Review).filter(
            and_(Review.appointment_id == appointment_id, Review.is_deleted == False)
        ).first()

    def get_pending_reviews(self) -> List[Review]:
        return self.db.query(Review).filter(
            and_(
                Review.is_approved == False,
                Review.is_deleted == False
            )
        ).order_by(Review.created_at).all()

    def get_recent_reviews(self, limit: int = 10) -> List[Review]:
        return self.db.query(Review).filter(
            and_(
                Review.is_approved == True,
                Review.is_deleted == False
            )
        ).order_by(desc(Review.created_at)).limit(limit).all()

    def get_top_reviews(self, min_rating: int = 4, limit: int = 10) -> List[Review]:
        return self.db.query(Review).filter(
            and_(
                Review.rating >= min_rating,
                Review.is_approved == True,
                Review.is_deleted == False
            )
        ).order_by(desc(Review.rating), desc(Review.created_at)).limit(limit).all()

    def calculate_dentist_rating(self, dentist_id: int) -> dict:
        result = self.db.query(
            func.avg(Review.rating).label('average'),
            func.count(Review.id).label('count')
        ).filter(
            and_(
                Review.dentist_id == dentist_id,
                Review.is_approved == True,
                Review.is_deleted == False
            )
        ).first()

        return {
            "average_rating": float(result.average) if result.average else 0.0,
            "total_reviews": result.count
        }

    def get_rating_distribution(self, dentist_id: int) -> dict:
        results = self.db.query(
            Review.rating,
            func.count(Review.id).label('count')
        ).filter(
            and_(
                Review.dentist_id == dentist_id,
                Review.is_approved == True,
                Review.is_deleted == False
            )
        ).group_by(Review.rating).all()

        distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        for result in results:
            distribution[result.rating] = result.count

        return distribution

    def can_user_review(self, user_id: int, appointment_id: int) -> bool:
        existing_review = self.get_by_appointment(appointment_id)
        return existing_review is None

    def get_dentist_reviews_stats(self, dentist_id: int) -> dict:
        stats = self.calculate_dentist_rating(dentist_id)
        distribution = self.get_rating_distribution(dentist_id)
        
        positive_reviews = sum(distribution[rating] for rating in [4, 5])
        negative_reviews = sum(distribution[rating] for rating in [1, 2])
        
        return {
            **stats,
            "rating_distribution": distribution,
            "positive_reviews": positive_reviews,
            "negative_reviews": negative_reviews,
            "positive_percentage": (positive_reviews / stats["total_reviews"] * 100) if stats["total_reviews"] > 0 else 0
        }