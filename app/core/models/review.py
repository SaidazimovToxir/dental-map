"""
Review (Sharh/Baho) model
"""
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from .base import BaseModel
from datetime import datetime


class Review(BaseModel):
    """Sharh va baho modeli"""
    
    __tablename__ = "reviews"
    
    # Foreign keys
    user_id = Column(
        Integer, 
        ForeignKey("users.id", ondelete="CASCADE"), 
        nullable=False,
        index=True,
        comment="Mijoz ID"
    )
    
    dentist_id = Column(
        Integer, 
        ForeignKey("dentists.id", ondelete="CASCADE"), 
        nullable=False,
        index=True,
        comment="Stomatolog ID"
    )
    
    appointment_id = Column(
        Integer, 
        ForeignKey("appointments.id", ondelete="CASCADE"), 
        nullable=False,
        unique=True,
        comment="Qabul ID (har bir qabul uchun faqat bitta sharh)"
    )
    
    # Baho ma'lumotlari
    rating = Column(
        Integer, 
        nullable=False,
        comment="Baho (1-5 yulduz)"
    )
    
    # Sharh matni
    comment = Column(
        Text, 
        nullable=True,
        comment="Sharh matni"
    )
    
    # Baho kategoriyalari (ixtiyoriy)
    service_quality = Column(
        Integer, 
        nullable=True,
        comment="Xizmat sifati bahosi (1-5)"
    )
    
    professionalism = Column(
        Integer, 
        nullable=True,
        comment="Professionallik bahosi (1-5)"
    )
    
    communication = Column(
        Integer, 
        nullable=True,
        comment="Muloqot bahosi (1-5)"
    )
    
    cleanliness = Column(
        Integer, 
        nullable=True,
        comment="Tozalik bahosi (1-5)"
    )
    
    value_for_money = Column(
        Integer, 
        nullable=True,
        comment="Pul evaziga qiymat bahosi (1-5)"
    )
    
    # Tavsiya
    would_recommend = Column(
        Boolean, 
        nullable=True,
        comment="Boshqalarga tavsiya qiladimi"
    )
    
    # Moderatsiya
    is_approved = Column(
        Boolean, 
        default=True,
        comment="Admin tomonidan tasdiqlangan"
    )
    
    is_anonymous = Column(
        Boolean, 
        default=False,
        comment="Anonim sharh"
    )
    
    # Admin ma'lumotlari
    moderated_by = Column(
        Integer, 
        nullable=True,
        comment="Qaysi admin tomonidan moderatsiya qilingan"
    )
    
    moderated_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Moderatsiya qilingan vaqt"
    )
    
    rejection_reason = Column(
        Text, 
        nullable=True,
        comment="Rad etish sababi"
    )
    
    # O'zgarish tarixi
    edited_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Tahrirlangan vaqt"
    )
    
    # Relationships
    user = relationship("User", back_populates="reviews")
    dentist = relationship("Dentist", back_populates="reviews")
    appointment = relationship("Appointment", back_populates="review")
    
    @property
    def average_detailed_rating(self):
        """Batafsil baholarning o'rtachasi"""
        ratings = [
            r for r in [
                self.service_quality,
                self.professionalism,
                self.communication,
                self.cleanliness,
                self.value_for_money
            ] if r is not None
        ]
        
        if not ratings:
            return None
        
        return sum(ratings) / len(ratings)
    
    @property
    def is_positive(self):
        """Ijobiy sharh ekanligini tekshirish"""
        return self.rating >= 4
    
    @property
    def is_negative(self):
        """Salbiy sharh ekanligini tekshirish"""
        return self.rating <= 2
    
    @property
    def can_be_edited(self):
        """Tahrirlash mumkinligini tekshirish"""
        # Faqat yaratilganidan keyin 24 soat ichida tahrirlash mumkin
        if not self.created_at:
            return False
        
        time_diff = datetime.utcnow() - self.created_at
        return time_diff.total_seconds() <= 24 * 3600  # 24 soat
    
    def get_rating_text(self):
        """Baho matnini olish"""
        ratings = {
            1: "Juda yomon",
            2: "Yomon", 
            3: "O'rta",
            4: "Yaxshi",
            5: "Juda yaxshi"
        }
        return ratings.get(self.rating, "Noma'lum")
    
    def get_stars_display(self):
        """Yulduzcha ko'rinishini olish"""
        return "⭐" * self.rating + "☆" * (5 - self.rating)
    
    def approve(self, admin_id: int):
        """Sharhni tasdiqlash"""
        self.is_approved = True
        self.moderated_by = admin_id
        self.moderated_at = datetime.utcnow()
    
    def reject(self, admin_id: int, reason: str = None):
        """Sharhni rad etish"""
        self.is_approved = False
        self.moderated_by = admin_id
        self.moderated_at = datetime.utcnow()
        self.rejection_reason = reason
    
    def edit_content(self, new_rating: int = None, new_comment: str = None):
        """Sharh mazmunini tahrirlash"""
        if not self.can_be_edited:
            raise ValueError("Bu sharhni tahrirlash muddati o'tgan")
        
        if new_rating and 1 <= new_rating <= 5:
            self.rating = new_rating
        
        if new_comment is not None:
            self.comment = new_comment
        
        self.edited_at = datetime.utcnow()
    
    def __repr__(self):
        return f"<Review(id={self.id}, user_id={self.user_id}, dentist_id={self.dentist_id}, rating={self.rating})>"