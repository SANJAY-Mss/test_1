"""Add async processing fields to Report model

Revision ID: 001_async_processing
Revises: 
Create Date: 2026-02-15 21:03:00

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001_async_processing'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    """Add async processing and AI metadata fields to reports table"""
    
    # Add status field (replacing analysis_status)
    op.add_column('reports', sa.Column('status', sa.String(20), nullable=False, server_default='pending'))
    
    # Add progress tracking
    op.add_column('reports', sa.Column('progress', sa.Integer(), nullable=False, server_default='0'))
    
    # Add error message for failed reports
    op.add_column('reports', sa.Column('error_message', sa.Text(), nullable=True))
    
    # Add AI metadata fields
    op.add_column('reports', sa.Column('ai_response_raw', sa.Text(), nullable=True))
    op.add_column('reports', sa.Column('ai_response_time_ms', sa.Integer(), nullable=True))
    op.add_column('reports', sa.Column('ai_prompt_version', sa.String(20), nullable=True))
    op.add_column('reports', sa.Column('ai_success', sa.Boolean(), nullable=True))
    op.add_column('reports', sa.Column('ai_token_usage', sa.JSON(), nullable=True))
    
    # Add file_path field if it doesn't exist
    op.add_column('reports', sa.Column('file_path', sa.String(500), nullable=True))
    
    # Add updated_at timestamp
    op.add_column('reports', sa.Column('updated_at', sa.DateTime(), nullable=True))
    
    # Create index on status for faster queries
    op.create_index('ix_reports_status', 'reports', ['status'])
    
    # Migrate existing data: copy analysis_status to status if column exists
    op.execute("UPDATE reports SET status = COALESCE(analysis_status, 'pending') WHERE status = 'pending'")
    
    # Drop old analysis_status column if it exists
    try:
        op.drop_column('reports', 'analysis_status')
    except:
        pass  # Column might not exist


def downgrade():
    """Remove async processing fields"""
    
    # Drop index
    op.drop_index('ix_reports_status', table_name='reports')
    
    # Remove new columns
    op.drop_column('reports', 'updated_at')
    op.drop_column('reports', 'file_path')
    op.drop_column('reports', 'ai_token_usage')
    op.drop_column('reports', 'ai_success')
    op.drop_column('reports', 'ai_prompt_version')
    op.drop_column('reports', 'ai_response_time_ms')
    op.drop_column('reports', 'ai_response_raw')
    op.drop_column('reports', 'error_message')
    op.drop_column('reports', 'progress')
    op.drop_column('reports', 'status')
    
    # Restore analysis_status column
    op.add_column('reports', sa.Column('analysis_status', sa.String(20), nullable=False, server_default='pending'))
