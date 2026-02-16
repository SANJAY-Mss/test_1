from . import db
from datetime import datetime


class ChatHistory(db.Model):
    """Chat history model for storing AI chatbot conversations"""
    
    __tablename__ = 'chat_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Message details
    message_type = db.Column(db.String(20), nullable=False)  # user, assistant
    message = db.Column(db.Text, nullable=False)
    
    # Context
    report_id = db.Column(db.Integer, db.ForeignKey('reports.id', ondelete='SET NULL'))
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    def __init__(self, user_id, message_type, message, report_id=None):
        self.user_id = user_id
        self.message_type = message_type
        self.message = message
        self.report_id = report_id
    
    def to_dict(self):
        """Convert chat message to dictionary"""
        return {
            'id': self.id,
            'message_type': self.message_type,
            'message': self.message,
            'report_id': self.report_id,
            'created_at': self.created_at.isoformat()
        }
    
    def __repr__(self):
        return f'<ChatHistory {self.id}: {self.message_type}>'
