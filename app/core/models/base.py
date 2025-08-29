"""
Base model - barcha modellar uchun asosiy klass
"""
from sqlalchemy import Column, Integer, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime
import uuid
from sqlalchemy.dialects.postgresql import UUID

Base = declarative_base()


class BaseModel(Base):
    """Barcha modellar uchun asosiy klass"""
    
    __abstract__ = True
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Timestamps
    created_at = Column(
        DateTime(timezone=True), 
        server_default=func.now(),
        nullable=False,
        comment="Yaratilgan vaqt"
    )
    
    updated_at = Column(
        DateTime(timezone=True), 
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        comment="O'zgartirilgan vaqt"
    )
    
    # Soft delete
    is_active = Column(
        Boolean, 
        default=True, 
        nullable=False,
        comment="Faol holat"
    )
    
    is_deleted = Column(
        Boolean, 
        default=False, 
        nullable=False,
        comment="O'chirilgan holat (soft delete)"
    )
    
    deleted_at = Column(
        DateTime(timezone=True), 
        nullable=True,
        comment="O'chirilgan vaqt"
    )

    def soft_delete(self):
        """Soft delete - ma'lumotni o'chirmasdan nofaol qilish"""
        self.is_deleted = True
        self.is_active = False
        self.deleted_at = datetime.utcnow()

    def restore(self):
        """Soft delete'dan qayta tiklash"""
        self.is_deleted = False
        self.is_active = True
        self.deleted_at = None

    def to_dict(self):
        """Model'ni dictionary'ga aylantirish"""
        return {
            column.name: getattr(self, column.name)
            for column in self.__table__.columns
        }

    def __repr__(self):
        return f"<{self.__class__.__name__}(id={self.id})>"