from datetime import datetime
from pydantic import BaseModel, Field


class BorrowBookRequest(BaseModel):
    member_id: int
    book_id: int


class BorrowingRead(BaseModel):
    id: int
    member_id: int
    book_id: int
    borrowed_at: datetime
    due_date: datetime
    returned_at: datetime | None
    is_returned: bool

    model_config = {"from_attributes": True}


class ReservationRequest(BaseModel):
    member_id: int
    book_id: int


class ReservationRead(BaseModel):
    id: int
    member_id: int
    book_id: int
    reserved_at: datetime
    expires_at: datetime
    fulfilled_at: datetime | None
    is_active: bool

    model_config = {"from_attributes": True}
