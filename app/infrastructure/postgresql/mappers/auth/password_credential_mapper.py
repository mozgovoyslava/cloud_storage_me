from domain.auth.entities.password_credential import PasswordCredential
from domain.auth.value_objects import PasswordHash
from infrastructure.postgresql.tables import PasswordCredentialORM


class PasswordCredentialMapper:
    @staticmethod
    def to_domain(model: PasswordCredentialORM) -> PasswordCredential:
        return PasswordCredential(
            user_id=model.user_id,
            password_hash=PasswordHash(model.password_hash),
        )

    @staticmethod
    def to_orm(credential: PasswordCredential) -> PasswordCredentialORM:
        return PasswordCredentialORM(
            user_id=credential.user_id,
            password_hash=credential.password_hash.to_raw(),
        )
