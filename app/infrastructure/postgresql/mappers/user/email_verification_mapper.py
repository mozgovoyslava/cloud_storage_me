from domain.user.entities.email_verification import EmailVerification
from domain.user.value_objects import Email
from infrastructure.postgresql.tables import EmailVerificationORM


class EmailVerificationMapper:
    @staticmethod
    def to_domain(model: EmailVerificationORM) -> EmailVerification:
        return EmailVerification(
            id=model.id,
            user_id=model.user_id,
            email=Email(model.email),
            token_hash=model.token_hash,
            created_at=model.created_at,
            expires_at=model.expires_at,
            used_at=model.used_at,
        )

    @staticmethod
    def to_orm(
        verification: EmailVerification,
    ) -> EmailVerificationORM:
        return EmailVerificationORM(
            id=verification.id,
            user_id=verification.user_id,
            email=verification.email.to_raw(),
            token_hash=verification.token_hash,
            created_at=verification.created_at,
            expires_at=verification.expires_at,
            used_at=verification.used_at,
        )
