from uuid import UUID

from pydantic import BaseModel, SecretStr


class RegisterUserRequest(BaseModel):
    email: str
    password: SecretStr


class RegisterUserResponse(BaseModel):
    user_id: UUID


class LoginRequest(BaseModel):
    email: str
    password: SecretStr
