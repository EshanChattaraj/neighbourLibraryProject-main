from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, Field


class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    isbn: str = Field(..., min_length=10, max_length=17, pattern=r"^(97(8|9))?\d{9}(\d|X)$")
    published_year: int | None = Field(None, ge=1450, le=2100)
    authors: list[str] = Field(default_factory=list)
    categories: list[str] = Field(default_factory=list)
    is_available: bool = True


class BookCreate(BookBase):
    pass


class BookUpdate(BookBase):
    pass


class BookRead(BookBase):
    id: int
    cover_image_url: str | None = None
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {
        "from_attributes": True,
    }


class PaginatedBooksResponse(BaseModel):
    books: list[BookRead]
    total: int
    page: int
    page_size: int
    sort_by: str
    sort_order: str
    query: str | None = None
    authors: list[str] | None = None
    categories: list[str] | None = None
    available: bool | None = None
