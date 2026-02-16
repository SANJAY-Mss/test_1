from functools import wraps
from flask import request, jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from models import User, db


def token_required(f):
    """Decorator to require valid JWT token"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            current_user_id = get_jwt_identity()
            
            # Get user from database
            current_user = db.session.get(User, current_user_id)
            if not current_user:
                return jsonify({'error': 'User not found'}), 401
            
            # Pass user to the route
            return f(current_user=current_user, *args, **kwargs)
            
        except Exception as e:
            return jsonify({'error': 'Invalid or expired token'}), 401
    
    return decorated_function


def optional_token(f):
    """Decorator for optional JWT token"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request(optional=True)
            current_user_id = get_jwt_identity()
            
            current_user = None
            if current_user_id:
                current_user = db.session.get(User, current_user_id)
            
            return f(current_user=current_user, *args, **kwargs)
            
        except Exception:
            return f(current_user=None, *args, **kwargs)
    
    return decorated_function
