from typing import TypeVar, Generic, List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, asc
from app.core.models.base import BaseModel

T = TypeVar('T', bound=BaseModel)

class BaseRepository(Generic[T]):
    def __init__(self, db: Session, model: T):
        self.db = db
        self.model = model

    def create(self, obj_data: Dict[str, Any]) -> T:
        obj = self.model(**obj_data)
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def get_by_id(self, id: int) -> Optional[T]:
        return self.db.query(self.model).filter(
            and_(self.model.id == id, self.model.is_deleted == False)
        ).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        return self.db.query(self.model).filter(
            self.model.is_deleted == False
        ).offset(skip).limit(limit).all()

    def update(self, id: int, update_data: Dict[str, Any]) -> Optional[T]:
        obj = self.get_by_id(id)
        if obj:
            for key, value in update_data.items():
                setattr(obj, key, value)
            self.db.commit()
            self.db.refresh(obj)
        return obj

    def delete(self, id: int) -> bool:
        obj = self.get_by_id(id)
        if obj:
            obj.soft_delete()
            self.db.commit()
            return True
        return False

    def hard_delete(self, id: int) -> bool:
        obj = self.get_by_id(id)
        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True
        return False

    def get_by_field(self, field: str, value: Any) -> Optional[T]:
        return self.db.query(self.model).filter(
            and_(getattr(self.model, field) == value, self.model.is_deleted == False)
        ).first()

    def get_all_by_field(self, field: str, value: Any) -> List[T]:
        return self.db.query(self.model).filter(
            and_(getattr(self.model, field) == value, self.model.is_deleted == False)
        ).all()

    def count(self) -> int:
        return self.db.query(self.model).filter(self.model.is_deleted == False).count()

    def exists(self, id: int) -> bool:
        return self.db.query(self.model).filter(
            and_(self.model.id == id, self.model.is_deleted == False)
        ).first() is not None