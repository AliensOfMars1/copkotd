"""add password reset fields to users

Revision ID: fd468faee6fa
Revises: 1c2697dfcf48
Create Date: 2026-11-30 23:01:04.481410

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'fd468faee6fa'
down_revision = '1c2697dfcf48'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('reset_token', sa.String(length=128), nullable=True))
        batch_op.add_column(sa.Column('reset_token_expires', sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column(
            'must_change_password',
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ))
        batch_op.create_index(batch_op.f('ix_users_reset_token'), ['reset_token'], unique=False)


def downgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_users_reset_token'))
        batch_op.drop_column('must_change_password')
        batch_op.drop_column('reset_token_expires')
        batch_op.drop_column('reset_token')