from domain.auth.entities.user_session import UserSession
from infrastructure.postgresql.tables import UserSessionORM


class UserSessionMapper:
    @staticmethod
    def to_domain(model: UserSessionORM) -> UserSession:
        return UserSession(
            id=model.id,
            user_id=model.user_id,
            token_hash=model.token_hash,
            created_at=model.created_at,
            expires_at=model.expires_at,
            revoked_at=model.revoked_at,
        )

    @staticmethod
    def to_orm(session: UserSession) -> UserSessionORM:
        return UserSessionORM(
            id=session.id,
            user_id=session.user_id,
            token_hash=session.token_hash,
            created_at=session.created_at,
            expires_at=session.expires_at,
            revoked_at=session.revoked_at,
        )
