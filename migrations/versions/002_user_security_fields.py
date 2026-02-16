"""Add security fields to User model

Revision ID: 002_user_security_fields
Revises: 001_async_processing
Create Date: 2026-02-15 21:13:00

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '002_user_security_fields'
down_revision = '001_async_processing'
branch_labels = None
depends_on = None


def upgrade():
    """Add security tracking fields to users table"""
    
    # Add failed login tracking
    op.add_column('users', sa.Column('failed_login_attempts', sa.Integer(), nullable=False, server_default='0'))
    
    # Add account lockout
    op.add_column('users', sa.Column('locked_until', sa.DateTime(), nullable=True))
    
    # Add login tracking
    op.add_column('users', sa.Column('last_login_attempt', sa.DateTime(), nullable=True))
    op.add_column('users', sa.Column('last_successful_login', sa.DateTime(), nullable=True))
    
    # Create index on locked_until for faster queries
    op.create_index('ix_users_locked_until', 'users', ['locked_until'])


def downgrade():
    """Remove security tracking fields"""
    
    # Drop index
    op.drop_index('ix_users_locked_until', table_name='users')
    
    # Remove columns
    op.drop_column('users', 'last_successful_login')
    op.drop_column('users', 'last_login_attempt')
    op.drop_column('users', 'locked_until')
    op.drop_column('users', 'failed_login_attempts')
