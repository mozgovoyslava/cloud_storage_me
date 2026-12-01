from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    host: str = Field(default="0.0.0.0", validation_alias="HTTP_HOST")
    port: int = Field(default=8000, validation_alias="HTTP_PORT")
    reload: bool = Field(default=False, validation_alias="HTTP_RELOAD")
    database_url: str = Field(validation_alias="DATABASE_URL", repr=False)

    session_cookie_secure: bool = Field(
        default=True,
        validation_alias="SESSION_COOKIE_SECURE",
    )


def load_config() -> Config:
    return Config.model_validate({})
