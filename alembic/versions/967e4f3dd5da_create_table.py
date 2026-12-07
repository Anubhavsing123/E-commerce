"""create table

Revision ID: 967e4f3dd5da
Revises: 2b37b338084b
Create Date: 2026-10-01 20:14:22.498102

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision: str = '967e4f3dd5da'
down_revision: Union[str, Sequence[str], None] = '2b37b338084b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # order already exists
    # order_item already exists

    op.create_table(
        'payments',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('order_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('amount', sa.Float(), nullable=False),
        sa.Column(
            'status',
            sa.Enum(
                'pending',
                'success',
                'failed',
                'cancelled',
                name='paymentstatus'
            ),
            nullable=False
        ),
        sa.Column(
            'payment_gate',
            sa.Enum(
                'mock',
                'razorpay',
                'payu',
                name='paymentgateways'
            ),
            nullable=False
        ),
        sa.Column('is_paid', sa.Boolean(), nullable=False),
        sa.Column('pg_order_id', sa.String(), nullable=True),
        sa.Column('pg_payment_id', sa.String(), nullable=True),
        sa.Column('pg_sing', sa.String(), nullable=True),
        sa.Column(
            'update_at',
            sa.DateTime(timezone=True),
            nullable=False
        ),
        sa.ForeignKeyConstraint(
            ['order_id'],
            ['order.id'],
            ondelete='CASCADE'
        ),
        sa.ForeignKeyConstraint(
            ['user_id'],
            ['user.id'],
            ondelete='CASCADE'
        ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('order_id')
    )

    op.create_index(
        op.f('ix_payments_id'),
        'payments',
        ['id'],
        unique=False
    )

    op.create_table(
        'shippingtrack',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('order_id', sa.Integer(), nullable=False),
        sa.Column(
            'status',
            sa.Enum(
                'pending',
                'process',
                'shipped',
                'delivered',
                'cancelled',
                name='shippingstatus'
            ),
            nullable=False
        ),
        sa.Column(
            'update_at',
            sa.DateTime(timezone=True),
            nullable=False
        ),
        sa.ForeignKeyConstraint(
            ['order_id'],
            ['order.id'],
            ondelete='CASCADE'
        ),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_index(
        op.f('ix_shippingtrack_id'),
        'shippingtrack',
        ['id'],
        unique=False
    )

    # Rename existing user column instead of deleting data
    op.alter_column(
        'user',
        'updated_at',
        new_column_name='update_at',
        existing_type=sa.DateTime(timezone=True),
        existing_nullable=False
    )