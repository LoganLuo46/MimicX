"""Merge multiple heads and add likes table

Revision ID: 9b92851765b6
Revises: 1f925580d0ef, 3e6fe31b3fbc
Create Date: 2025-04-27 21:30:21.548546

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '9b92851765b6'
down_revision = ('1f925580d0ef', '3e6fe31b3fbc')
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'likes',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('user_id', sa.Integer, nullable=False),
        sa.Column('post_id', sa.Integer, nullable=False),
    )


def downgrade():
    op.drop_table('likes')
