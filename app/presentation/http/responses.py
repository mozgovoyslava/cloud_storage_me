from pydantic import BaseModel, Field


class SuccessResponse[T](BaseModel):
    result: T


class Pagination(BaseModel):
    offset: int = Field(ge=0)
    limit: int = Field(ge=1)
    total: int = Field(ge=0)


class PaginatedResponse[T](BaseModel):
    result: list[T]
    pagination: Pagination


class ErrorDetail(BaseModel):
    path: list[str | int]
    message: str


class ErrorBody(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail]


class ErrorResponse(BaseModel):
    error: ErrorBody
