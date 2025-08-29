from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional

class BaseSchema(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        validate_assignment=True,
        arbitrary_types_allowed=True
    )

class BaseCreateSchema(BaseSchema):
    pass

class BaseUpdateSchema(BaseSchema):
    pass

class BaseResponseSchema(BaseSchema):
    id: int
    created_at: datetime
    updated_at: datetime
    is_active: bool = True
    is_deleted: bool = False
    deleted_at: Optional[datetime] = None

class PaginationSchema(BaseSchema):
    page: int = 1
    per_page: int = 10
    total: int
    total_pages: int
    has_next: bool
    has_prev: bool

class ResponseSchema(BaseSchema):
    success: bool
    message: str
    data: Optional[dict] = None
    error_code: Optional[str] = None