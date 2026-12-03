from uuid import UUID

from pydantic import BaseModel


class StorageAuthorizationUrlResponse(BaseModel):
    authorization_url: str


class StorageConnectionCreatedResponse(BaseModel):
    connection_id: UUID
