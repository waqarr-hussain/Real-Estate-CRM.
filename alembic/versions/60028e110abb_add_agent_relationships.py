
"""add agent relationships

Revision ID: 60028e110abb
Revises: 7687f950806e
Create Date: 2026-11-24 12:52:52.297497
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '60028e110abb'
down_revision: Union[str, Sequence[str], None] = '7687f950806e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    # CUSTOMERS relationship
    op.add_column(
        'customers',
        sa.Column('agent_id', sa.Integer(), nullable=False)
    )

    op.create_foreign_key(
        'customers_agent_id_fkey',
        'customers',
        'agents',
        ['agent_id'],
        ['id']
    )

    # LEADS relationship
    op.add_column(
        'leads',
        sa.Column('agent_id', sa.Integer(), nullable=False)
    )

    op.create_foreign_key(
        'leads_agent_id_fkey',
        'leads',
        'agents',
        ['agent_id'],
        ['id']
    )

    # PROPERTIES relationship
    op.add_column(
        'properties',
        sa.Column('agent_id', sa.Integer(), nullable=False)
    )

    op.create_foreign_key(
        'properties_agent_id_fkey',
        'properties',
        'agents',
        ['agent_id'],
        ['id']
    )


def downgrade() -> None:
    """Downgrade schema."""

    # Drop PROPERTIES relationship
    op.drop_constraint(
        'properties_agent_id_fkey',
        'properties',
        type_='foreignkey'
    )
    op.drop_column('properties', 'agent_id')

    # Drop LEADS relationship
    op.drop_constraint(
        'leads_agent_id_fkey',
        'leads',
        type_='foreignkey'
    )
    op.drop_column('leads', 'agent_id')

    # Drop CUSTOMERS relationship
    op.drop_constraint(
        'customers_agent_id_fkey',
        'customers',
        type_='foreignkey'
    )
    op.drop_column('customers', 'agent_id')
