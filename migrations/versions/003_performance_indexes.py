"""Add database indexes for performance

Revision ID: 003_performance_indexes
Revises: 002_user_security_fields
Create Date: 2026-02-15 21:15:00

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '003_performance_indexes'
down_revision = '002_user_security_fields'
branch_labels = None
depends_on = None


def upgrade():
    """Add performance indexes"""
    
    # Reports table indexes
    op.create_index('ix_reports_user_id_created_at', 'reports', ['user_id', 'created_at'])
    op.create_index('ix_reports_user_id_status', 'reports', ['user_id', 'status'])
    
    # Errors table indexes
    op.create_index('ix_errors_report_id_severity', 'errors', ['report_id', 'severity'])
    
    # Suggestions table indexes
    op.create_index('ix_suggestions_report_id_priority', 'suggestions', ['report_id', 'priority'])
    
    # Chat history indexes
    op.create_index('ix_chat_history_user_id_created_at', 'chat_history', ['user_id', 'created_at'])


def downgrade():
    """Remove performance indexes"""
    
    # Drop indexes
    op.drop_index('ix_chat_history_user_id_created_at', table_name='chat_history')
    op.drop_index('ix_suggestions_report_id_priority', table_name='suggestions')
    op.drop_index('ix_errors_report_id_severity', table_name='errors')
    op.drop_index('ix_reports_user_id_status', table_name='reports')
    op.drop_index('ix_reports_user_id_created_at', table_name='reports')
