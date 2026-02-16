from functools import wraps
from flask import request, jsonify
from datetime import datetime, timedelta
from collections import defaultdict
import threading


class RateLimiter:
    """In-memory rate limiter for API endpoints"""
    
    def __init__(self):
        self.requests = defaultdict(list)
        self.lock = threading.Lock()
    
    def is_allowed(self, key, max_requests, window_seconds):
        """Check if request is allowed based on rate limit"""
        with self.lock:
            now = datetime.utcnow()
            window_start = now - timedelta(seconds=window_seconds)
            
            # Get requests for this key
            if key in self.requests:
                # Remove old requests outside the window
                self.requests[key] = [
                    req_time for req_time in self.requests[key]
                    if req_time > window_start
                ]
                
                # Check if limit exceeded
                if len(self.requests[key]) >= max_requests:
                    return False
            
            # Add current request
            self.requests[key].append(now)
            return True
    
    def cleanup(self):
        """Clean up old entries (call periodically)"""
        with self.lock:
            now = datetime.utcnow()
            keys_to_delete = []
            
            for key, times in self.requests.items():
                # Remove entries older than 1 hour
                cutoff = now - timedelta(hours=1)
                self.requests[key] = [t for t in times if t > cutoff]
                
                if not self.requests[key]:
                    keys_to_delete.append(key)
            
            for key in keys_to_delete:
                del self.requests[key]


# Global rate limiter instance
rate_limiter = RateLimiter()


def rate_limit(max_per_minute=60, max_per_hour=1000):
    """Decorator to apply rate limiting to routes"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Get identifier (user ID or IP)
            if hasattr(request, 'current_user') and request.current_user:
                identifier = f"user_{request.current_user.id}"
            else:
                identifier = f"ip_{request.remote_addr}"
            
            # Check minute limit
            minute_key = f"{identifier}_minute"
            if not rate_limiter.is_allowed(minute_key, max_per_minute, 60):
                return jsonify({
                    'error': 'Rate limit exceeded',
                    'message': 'Too many requests. Please try again later.'
                }), 429
            
            # Check hour limit
            hour_key = f"{identifier}_hour"
            if not rate_limiter.is_allowed(hour_key, max_per_hour, 3600):
                return jsonify({
                    'error': 'Rate limit exceeded',
                    'message': 'Hourly limit reached. Please try again later.'
                }), 429
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator


def get_client_ip():
    """Get client IP address from request"""
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    return request.remote_addr
