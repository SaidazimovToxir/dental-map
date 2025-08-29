from typing import TypeVar, Generic, List, Optional, Dict, Any
from sqlalchemy.orm import Session
from app.core.repositories.base_repository import BaseRepository

T = TypeVar('T')

class BaseService(Generic[T]):
    def __init__(self, db: Session, repository: BaseRepository[T]):
        self.db = db
        self.repository = repository

    def create(self, data: Dict[str, Any]) -> T:
        return self.repository.create(data)

    def get_by_id(self, id: int) -> Optional[T]:
        return self.repository.get_by_id(id)

    def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        return self.repository.get_all(skip, limit)

    def update(self, id: int, data: Dict[str, Any]) -> Optional[T]:
        return self.repository.update(id, data)

    def delete(self, id: int) -> bool:
        return self.repository.delete(id)

    def hard_delete(self, id: int) -> bool:
        return self.repository.hard_delete(id)

    def exists(self, id: int) -> bool:
        return self.repository.exists(id)

    def count(self) -> int:
        return self.repository.count()