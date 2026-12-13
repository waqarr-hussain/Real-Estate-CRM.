"""add lead link to customers

Revision ID: b803676775f1
Revises: ec4262d1a9c6
Create Date: 2026-12-11 21:08:17.565801

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b803676775f1"
down_revision: Union[str, Sequence[str], None] = "ec4262d1a9c6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    op.add_column(
        "customers",
        sa.Column("lead_id", sa.Integer(), nullable=True)
    )

    op.create_unique_constraint(
        "uq_customers_lead_id",
        "customers",
        ["lead_id"]
    )

    op.create_foreign_key(
        "fk_customers_lead_id_leads",
        "customers",
        "leads",
        ["lead_id"],
        ["id"]
    )


def downgrade() -> None:

    op.drop_constraint(
        "fk_customers_lead_id_leads",
        "customers",
        type_="foreignkey"
    )

    op.drop_constraint(
        "uq_customers_lead_id",
        "customers",
        type_="unique"
    )

    op.drop_column(
        "customers",
        "lead_id"
    )
