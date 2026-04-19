from typing import TypeVar, Generic, List
from pydantic import BaseModel
from sqlalchemy.orm import Query
import math

T = TypeVar('T')


class PageResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


class Pagination:
    @staticmethod
    def paginate(query: Query, page: int = 1, page_size: int = 20) -> PageResponse:
        page = max(1, page)
        page_size = min(100, max(1, page_size))

        total = query.count()
        total_pages = math.ceil(total / page_size) if total > 0 else 1

        offset = (page - 1) * page_size
        items = query.offset(offset).limit(page_size).all()

        return PageResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1
        )