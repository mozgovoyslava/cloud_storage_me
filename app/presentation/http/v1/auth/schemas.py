from uuid import UUID

from pydantic import BaseModel, Field, SecretStr


class RegisterUserRequest(BaseModel):
    email: str
    password: SecretStr = Field(min_length=1)


class RegisterUserResponse(BaseModel):
    user_id: UUID


class LoginRequest(BaseModel):
    email: str
    password: SecretStr