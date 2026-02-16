from . import db
from datetime import datetime


class Error(db.Model):
    """Error model for tracking validation and analysis errors"""
    
    __tablename__ = 'errors'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('reports.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Error details
    error_type = db.Column(db.String(50), nullable=False, index=True)  # grammar, formatting, structural
    severity = db.Column(db.String(20), nullable=False, index=True)  # low, medium, high, critical
    
    # Location
    line_number = db.Column(db.Integer)
    section = db.Column(db.String(100))
    
    # Description
    description = db.Column(db.Text, nullable=False)
    suggestion = db.Column(db.Text)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def __init__(self, report_id, error_type, severity, description, suggestion=None, line_number=None, section=None):
        self.report_id = report_id
        self.error_type = error_type
        self.severity = severity
        self.description = description
        self.suggestion = suggestion
        self.line_number = line_number
        self.section = section
    
    def to_dict(self):
        """Convert error to dictionary"""
        return {
            'id': self.id,
            'error_type': self.error_type,
            'severity': self.severity,
            'line_number': self.line_number,
            'section': self.section,
            'description': self.description,
            'suggestion': self.suggestion,
            'created_at': self.created_at.isoformat()
        }
    
    @staticmethod
    def get_severity_order():
        """Return severity levels in order"""
        return ['low', 'medium', 'high', 'critical']
    
    def __repr__(self):
        return f'<Error {self.id}: {self.error_type} - {self.severity}>'
