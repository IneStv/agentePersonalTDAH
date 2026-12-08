"""Vincula eventos, hábitos y métricas con usuarios

Revision ID: 31b7d4a90c2e
Revises: a7c92f1d4e30
Create Date: 2026-12-08 09:48:00

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "31b7d4a90c2e"
down_revision = "a7c92f1d4e30"
branch_labels = None
depends_on = None


def _existing_habit_order_constraint() -> str:
    dialect_name = op.get_context().dialect.name
    if dialect_name == "mysql":
        return "order"
    if dialect_name == "postgresql":
        return "habits_order_key"
    raise RuntimeError(
        f"Unsupported database dialect for this migration: {dialect_name}"
    )


def upgrade() -> None:
    op.drop_constraint(
        _existing_habit_order_constraint(), "habits", type_="unique"
    )

    for table_name in ("events", "habits", "metrics"):
        op.add_column(
            table_name, sa.Column("user_id", sa.Integer(), nullable=True)
        )
        op.create_foreign_key(
            f"fk_{table_name}_user_id_users",
            table_name,
            "users",
            ["user_id"],
            ["id"],
        )
        op.create_index(
            f"ix_{table_name}_user_id", table_name, ["user_id"], unique=False
        )

    op.create_unique_constraint(
        "uq_habits_user_order", "habits", ["user_id", "order"]
    )


def downgrade() -> None:
    op.drop_constraint("uq_habits_user_order", "habits", type_="unique")

    for table_name in ("metrics", "habits", "events"):
        op.drop_index(f"ix_{table_name}_user_id", table_name=table_name)
        op.drop_constraint(
            f"fk_{table_name}_user_id_users", table_name, type_="foreignkey"
        )
        op.drop_column(table_name, "user_id")

    op.create_unique_constraint("uq_habits_order", "habits", ["order"])
