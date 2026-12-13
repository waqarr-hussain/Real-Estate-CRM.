"""remove redundant primary key indexes

Revision ID: b835cb00de27
Revises: 60028e110abb
Create Date: 2026-11-27 21:01:12.407558
"""

from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'b835cb00de27'
down_revision: Union[str, Sequence[str], None] = '60028e110abb'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.drop_index('ix_agents_id', table_name='agents')
    op.drop_index('ix_customers_id', table_name='customers')
    op.drop_index('ix_leads_id', table_name='leads')
    op.drop_index('ix_properties_id', table_name='properties')


def downgrade() -> None:
    """Downgrade schema."""

    op.create_index(
        'ix_properties_id', 'properties', ['id'], unique=False
    )
    op.create_index(
        'ix_leads_id', 'leads', ['id'], unique=False
    )
    op.create_index(
        'ix_customers_id', 'customers', ['id'], unique=False
    )
    op.create_index(
        'ix_agents_id', 'agents', ['id'], unique=False
    )