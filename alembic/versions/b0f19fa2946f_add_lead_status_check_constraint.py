
"""add lead status check constraint

Revision ID: b0f19fa2946f
Revises: b835cb00de27
"""

from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "b0f19fa2946f"
down_revision: Union[str, Sequence[str], None] = "b835cb00de27"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_leads_status",
        "leads",
        "status IN ('new', 'contacted', 'qualified', 'converted', 'lost')",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_leads_status",
        "leads",
        type_="check",
    )
