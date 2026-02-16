from . import db
from datetime import datetime


class Suggestion(db.Model):
    """Suggestion model for AI-generated improvement recommendations"""
    
    __tablename__ = 'suggestions'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('reports.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Suggestion details
    category = db.Column(db.String(50), nullable=False)  # content, structure, formatting, style
    priority = db.Column(db.String(20), nullable=False, index=True)  # low, medium, high
    
    # Content
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def __init__(self, report_id, category, priority, title, description):
        self.report_id = report_id
        self.category = category
        self.priority = priority
        self.title = title
        self.description = description
    
    def to_dict(self):
        """Convert suggestion to dictionary"""
        return {
            'id': self.id,
            'category': self.category,
            'priority': self.priority,
            'title': self.title,
            'description': self.description,
            'created_at': self.created_at.isoformat()
        }
    
    @staticmethod
    def get_priority_order():
        """Return priority levels in order"""
        return ['low', 'medium', 'high']
    
    def __repr__(self):
        return f'<Suggestion {self.id}: {self.title}>'
