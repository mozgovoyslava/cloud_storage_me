from dataclasses import dataclass


DEFAULT_PAGE_LIMIT = 20
MAX_PAGE_LIMIT = 100


@dataclass(frozen=True, kw_only=True)
class PaginationParams:
    offset: int = 0
    limit: int = DEFAULT_PAGE_LIMIT


@dataclass(frozen=True, kw_only=True)
class Page[T]:
    items: list[T]
    total: int
    pagination: PaginationParams
