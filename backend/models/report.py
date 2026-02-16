from . import db
from datetime import datetime
import json


class Report(db.Model):
    """Report model for storing uploaded reports and analysis results"""
    
    __tablename__ = 'reports'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # File metadata
    filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False) # New field
    
    # Processing status
    status = db.Column(db.String(20), default='pending', nullable=False)  # pending, processing, completed, failed
    progress = db.Column(db.Integer, default=0)  # 0-100
    error_message = db.Column(db.Text)
    
    # Analysis results
    analysis_results = db.Column(db.JSON)
    
    # Scores
    compliance_score = db.Column(db.Float)
    grammar_score = db.Column(db.Float)
    formatting_score = db.Column(db.Float)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    analyzed_at = db.Column(db.DateTime)
    
    # Relationships
    errors = db.relationship('Error', backref='report', lazy='dynamic', cascade='all, delete-orphan')
    suggestions = db.relationship('Suggestion', backref='report', lazy='dynamic', cascade='all, delete-orphan')
    
    def __init__(self, user_id, filename, file_type, file_size):
        self.user_id = user_id
        self.filename = filename
        self.file_type = file_type
        self.file_size = file_size
        self.status = 'pending' # Changed from analysis_status
    
    def set_analysis_results(self, results, compliance_score, grammar_score, formatting_score):
        """Set analysis results and mark as completed"""
        self.analysis_results = results
        self.compliance_score = compliance_score
        self.grammar_score = grammar_score
        self.formatting_score = formatting_score
        self.status = 'completed'
        self.progress = 100
    
    def mark_as_failed(self, error_message):
        """Mark report as failed"""
        self.status = 'failed'
        self.error_message = error_message
        self.progress = 0
    
    def update_progress(self, progress, status=None):
        """Update processing progress"""
        self.progress = min(100, max(0, progress))
        if status:
            self.status = status
    
    def set_ai_metadata(self, response_time_ms, prompt_version, success, raw_response=None, token_usage=None):
        """Set AI analysis metadata"""
        self.ai_response_time_ms = response_time_ms
        self.ai_prompt_version = prompt_version
        self.ai_success = success
        if raw_response:
            self.ai_response_raw = raw_response
        if token_usage:
            self.ai_token_usage = token_usage
    
    def to_dict(self, include_errors=False):
        """Convert report to dictionary"""
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'filename': self.filename,
            'status': self.status,
            'progress': self.progress,
            'compliance_score': self.compliance_score,
            'grammar_score': self.grammar_score,
            'formatting_score': self.formatting_score,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        # Include error message if failed
        if self.status == 'failed' and self.error_message:
            data['error_message'] = self.error_message
        
        # Include AI metadata if available
        if self.ai_response_time_ms:
            data['ai_metadata'] = {
                'response_time_ms': self.ai_response_time_ms,
                'prompt_version': self.ai_prompt_version,
                'success': self.ai_success
            }
        
        # Include analysis results if completed
        if self.status == 'completed' and self.analysis_results:
            data['analysis_results'] = self.analysis_results
        
        # Include errors if requested
        if include_errors:
            data['errors'] = [error.to_dict() for error in self.errors]
            data['suggestions'] = [suggestion.to_dict() for suggestion in self.suggestions]
        
        return data
    
    def __repr__(self):
        return f'<Report {self.id}: {self.filename}>'
