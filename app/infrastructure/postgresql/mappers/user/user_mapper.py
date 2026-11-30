from domain.user.entities.user import User
from domain.user.value_objects import Email
from infrastructure.postgresql.tables import UserORM


class UserMapper:
    @staticmethod
    def to_domain(model: UserORM) -> User:
        return User(
            id=model.id,
            email=Email(model.email),
            created_at=model.created_at,
            email_verified_at=model.email_verified_at,
        )

    @staticmethod
    def to_orm(user: User) -> UserORM:
        return UserORM(
            id=user.id,
            email=user.email.to_raw(),
            created_at=user.created_at,
            email_verified_at=user.email_verified_at,
        )
