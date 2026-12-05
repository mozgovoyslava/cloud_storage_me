from application.cloud_storage.interfaces.storage_connection_repo import (
    StorageConnectionRecord,
)
from infrastructure.postgresql.tables import StorageConnectionORM


class StorageConnectionMapper:
    @staticmethod
    def to_record(model: StorageConnectionORM) -> StorageConnectionRecord:
        return StorageConnectionRecord(
            id=model.id,
            user_id=model.user_id,
            provider=model.provider,
            external_account_id=model.external_account_id,
            status=model.status,
            created_at=model.created_at,
            encrypted_access_token=model.encrypted_access_token,
            encrypted_refresh_token=model.encrypted_refresh_token,
            access_token_expires_at=model.access_token_expires_at,
        )

    @staticmethod
    def to_values(connection: StorageConnectionRecord) -> dict[str, object]:
        return {
            "id": connection.id,
            "user_id": connection.user_id,
            "provider": connection.provider,
            "external_account_id": connection.external_account_id,
            "status": connection.status,
            "created_at": connection.created_at,
            "encrypted_access_token": connection.encrypted_access_token,
            "encrypted_refresh_token": connection.encrypted_refresh_token,
            "access_token_expires_at": connection.access_token_expires_at,
        }
