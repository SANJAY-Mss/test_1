from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .user import User
from .report import Report
from .error import Error
from .suggestion import Suggestion
from .chat_history import ChatHistory

__all__ = ['db', 'User', 'Report', 'Error', 'Suggestion', 'ChatHistory']
