from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from .base_service import BaseService
from app.core.repositories.review_repository import ReviewRepository
from app.core.models.review import Review

class ReviewService(BaseService[Review]):
    def __init__(self, db: Session):
        self.repository = ReviewRepository(db)
        super().__init__(db, self.repository)

    def create_review(self, user_id: int, dentist_id: int, appointment_id: int,
                     rating: int, comment: str = None, service_quality: int = None,
                     professionalism: int = None, communication: int = None,
                     cleanliness: int = None, value_for_money: int = None,
                     would_recommend: bool = None, is_anonymous: bool = False) -> Optional[Review]:
        
        if not self.repository.can_user_review(user_id, appointment_id):
            return None
        
        if not (1 <= rating <= 5):
            return None
            
        review_data = {
            "user_id": user_id,
            "dentist_id": dentist_id,
            "appointment_id": appointment_id,
            "rating": rating,
            "comment": comment,
            "service_quality": service_quality,
            "professionalism": professionalism,
            "communication": communication,
            "cleanliness": cleanliness,
            "value_for_money": value_for_money,
            "would_recommend": would_recommend,
            "is_anonymous": is_anonymous
        }
        
        review = self.repository.create(review_data)
        
        # Update dentist rating
        self._update_dentist_rating(dentist_id)
        
        return review

    def get_dentist_reviews(self, dentist_id: int) -> List[Review]:
        return self.repository.get_by_dentist(dentist_id)

    def get_user_reviews(self, user_id: int) -> List[Review]:
        return self.repository.get_by_user(user_id)

    def get_pending_reviews(self) -> List[Review]:
        return self.repository.get_pending_reviews()

    def approve_review(self, review_id: int, admin_id: int) -> Optional[Review]:
        review = self.get_by_id(review_id)
        if review:
            review.approve(admin_id)
            self.db.commit()
            
            # Update dentist rating after approval
            self._update_dentist_rating(review.dentist_id)
            
            return review
        return None

    def reject_review(self, review_id: int, admin_id: int, reason: str = None) -> Optional[Review]:
        review = self.get_by_id(review_id)
        if review:
            review.reject(admin_id, reason)
            self.db.commit()
            return review
        return None

    def edit_review(self, review_id: int, new_rating: int = None, 
                   new_comment: str = None) -> Optional[Review]:
        review = self.get_by_id(review_id)
        if review and review.can_be_edited:
            review.edit_content(new_rating, new_comment)
            self.db.commit()
            
            # Update dentist rating if rating changed
            if new_rating:
                self._update_dentist_rating(review.dentist_id)
                
            return review
        return None

    def get_recent_reviews(self, limit: int = 10) -> List[Review]:
        return self.repository.get_recent_reviews(limit)

    def get_top_reviews(self, min_rating: int = 4, limit: int = 10) -> List[Review]:
        return self.repository.get_top_reviews(min_rating, limit)

    def calculate_dentist_rating(self, dentist_id: int) -> Dict[str, Any]:
        return self.repository.calculate_dentist_rating(dentist_id)

    def get_dentist_reviews_stats(self, dentist_id: int) -> Dict[str, Any]:
        return self.repository.get_dentist_reviews_stats(dentist_id)

    def get_rating_distribution(self, dentist_id: int) -> Dict[int, int]:
        return self.repository.get_rating_distribution(dentist_id)

    def can_user_review_appointment(self, user_id: int, appointment_id: int) -> bool:
        return self.repository.can_user_review(user_id, appointment_id)

    def _update_dentist_rating(self, dentist_id: int):
        """Update dentist's overall rating based on approved reviews"""
        rating_data = self.repository.calculate_dentist_rating(dentist_id)
        
        from app.core.repositories.dentist_repository import DentistRepository
        dentist_repo = DentistRepository(self.db)
        
        dentist_repo.update(dentist_id, {
            "rating": rating_data["average_rating"],
            "review_count": rating_data["total_reviews"]
        })

    def get_review_statistics(self) -> Dict[str, Any]:
        total_reviews = self.count()
        pending_reviews = len(self.get_pending_reviews())
        approved_reviews = total_reviews - pending_reviews
        
        # Get rating distribution for all reviews
        from sqlalchemy import func
        rating_dist = self.db.query(
            Review.rating,
            func.count(Review.id).label('count')
        ).filter(
            Review.is_approved == True,
            Review.is_deleted == False
        ).group_by(Review.rating).all()
        
        distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        for result in rating_dist:
            distribution[result.rating] = result.count
        
        positive_reviews = distribution[4] + distribution[5]
        negative_reviews = distribution[1] + distribution[2]
        
        return {
            "total_reviews": total_reviews,
            "approved_reviews": approved_reviews,
            "pending_reviews": pending_reviews,
            "rating_distribution": distribution,
            "positive_reviews": positive_reviews,
            "negative_reviews": negative_reviews,
            "positive_percentage": (positive_reviews / approved_reviews * 100) if approved_reviews > 0 else 0
        }