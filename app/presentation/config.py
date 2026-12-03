from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )

    host: str = Field(default="0.0.0.0", validation_alias="HTTP_HOST")
    port: int = Field(default=8000, validation_alias="HTTP_PORT")
    reload: bool = Field(default=False, validation_alias="HTTP_RELOAD")
    database_url: str = Field(validation_alias="DATABASE_URL", repr=False)
    session_cookie_secure: bool = Field(
        default=True,
        validation_alias="SESSION_COOKIE_SECURE",
    )

    google_client_id: str | None = None
    google_client_secret: SecretStr | None = None
    google_redirect_uri: str | None = None
    google_drive_scope: str | None = None

    yandex_client_id: str | None = None
    yandex_client_secret: SecretStr | None = None
    yandex_redirect_uri: str | None = None
    yandex_disk_scope: str | None = None

    storage_oauth_attempt_key: SecretStr | None = None
    storage_credentials_key: SecretStr = Field(validation_alias="STORAGE_CREDENTIALS_KEY")


def load_config() -> Config:
    return Config.model_validate({})
