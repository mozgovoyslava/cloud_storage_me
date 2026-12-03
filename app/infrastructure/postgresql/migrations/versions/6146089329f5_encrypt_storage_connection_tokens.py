"""encrypt storage connection tokens

Revision ID: 6146089329f5
Revises: 49aa5c236155
Create Date: 2026-12-03 18:06:37.585760

"""
from collections.abc import Callable

import sqlalchemy as sa
from alembic import op

from infrastructure.common.fernet_cipher import FernetCipher
from presentation.config import load_config


revision = "6146089329f5"
down_revision = "49aa5c236155"
branch_labels = None
depends_on = None

TABLE = "storage_connections"


def upgrade() -> None:
    cipher = _load_cipher()
    op.alter_column(TABLE, "access_token", new_column_name="encrypted_access_token")
    op.alter_column(TABLE, "refresh_token", new_column_name="encrypted_refresh_token")
    _rewrite_tokens("encrypted_access_token", "encrypted_refresh_token", cipher.encrypt)


def downgrade() -> None:
    cipher = _load_cipher()
    op.alter_column(TABLE, "encrypted_access_token", new_column_name="access_token")
    op.alter_column(TABLE, "encrypted_refresh_token", new_column_name="refresh_token")
    _rewrite_tokens("access_token", "refresh_token", cipher.decrypt)


def _load_cipher() -> FernetCipher:
    if op.get_context().as_sql:
        raise RuntimeError("Для преобразования OAuth-токенов нужно подключение к БД")

    key = load_config().storage_credentials_key.get_secret_value()
    return FernetCipher(key)


def _rewrite_tokens(
    access_column: str,
    refresh_column: str,
    convert: Callable[[str], str],
) -> None:
    table = sa.table(
        TABLE,
        sa.column("id", sa.Uuid),
        sa.column(access_column, sa.Text),
        sa.column(refresh_column, sa.Text),
    )
    connection = op.get_bind()
    rows = connection.execute(sa.select(table)).all()
    for connection_id, access_token, refresh_token in rows:
        connection.execute(
            table.update()
            .where(table.c.id == connection_id)
            .values(
                {
                    access_column: convert(access_token),
                    refresh_column: convert(refresh_token) if refresh_token is not None else None,
                },
            ),
        )
