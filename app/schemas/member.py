from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class MemberBase(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=255)
    email: EmailStr
    phone: str | None = Field(None, max_length=50)


class MemberCreate(MemberBase):
    pass


class MemberUpdate(MemberBase):
    pass


class MemberRead(MemberBase):
    id: int
    is_active: bool
    created_at: datetime

    model_config = {
        "from_attributes": True,
    }


class MemberHistoryRead(BaseModel):
    id: int
    action: str
    note: str | None
    created_at: datetime

    model_config = {
        "from_attributes": True,
    }


class PaginatedMembersResponse(BaseModel):
    members: list[MemberRead]
    total: int
    page: int
    page_size: int
