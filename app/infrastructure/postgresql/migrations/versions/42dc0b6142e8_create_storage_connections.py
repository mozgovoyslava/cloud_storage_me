"""Create storage connections."""

import sqlalchemy as sa
from alembic import op


revision = "42dc0b6142e8"
down_revision = "a982d1aae172"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "storage_connections",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("provider", sa.String(6), nullable=False),
        sa.Column("external_account_id", sa.Text(), nullable=False),
        sa.Column("status", sa.String(15), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_storage_connections")),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_storage_connections_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint(
            "user_id",
            "provider",
            "external_account_id",
            name=op.f("uq_storage_connections_user_id_provider_external_account_id"),
        ),
        sa.CheckConstraint(
            "provider IN ('google', 'yandex')",
            name="ck_storage_connections_provider",
        ),
        sa.CheckConstraint(
            "status IN ('active', 'reauth_required')",
            name="ck_storage_connections_status",
        ),
    )


def downgrade() -> None:
    op.drop_table("storage_connections")
