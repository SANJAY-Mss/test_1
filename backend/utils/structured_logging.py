"""
Structured JSON logging with request timing
"""
import json
import logging
from logging.handlers import RotatingFileHandler
import os
from datetime import datetime
from flask import request, g
import time


def setup_logging(app):
    """Setup structured logging with rotation"""
    
    # Create logs directory
    log_dir = app.config.get('LOG_DIR', './logs')
    os.makedirs(log_dir, exist_ok=True)
    
    # Application log
    app_log_path = os.path.join(log_dir, 'application.log')
    app_handler = RotatingFileHandler(
        app_log_path,
        maxBytes=10485760,  # 10MB
        backupCount=10
    )
    app_handler.setLevel(logging.INFO)
    app_handler.setFormatter(JSONFormatter())
    
    # Security log
    security_log_path = os.path.join(log_dir, 'security.log')
    security_handler = RotatingFileHandler(
        security_log_path,
        maxBytes=10485760,  # 10MB
        backupCount=10
    )
    security_handler.setLevel(logging.WARNING)
    security_handler.setFormatter(JSONFormatter())
    
    # Audit log
    audit_log_path = os.path.join(log_dir, 'audit.log')
    audit_handler = RotatingFileHandler(
        audit_log_path,
        maxBytes=10485760,  # 10MB
        backupCount=10
    )
    audit_handler.setLevel(logging.INFO)
    audit_handler.setFormatter(JSONFormatter())
    
    # Configure app logger
    app.logger.addHandler(app_handler)
    app.logger.setLevel(logging.INFO)
    
    # Configure audit logger
    audit_logger = logging.getLogger('audit')
    audit_logger.addHandler(audit_handler)
    audit_logger.setLevel(logging.INFO)
    audit_logger.propagate = False
    
    # Configure security logger
    security_logger = logging.getLogger('security')
    security_logger.addHandler(security_handler)
    security_logger.setLevel(logging.WARNING)
    security_logger.propagate = False
    
    return app


class JSONFormatter(logging.Formatter):
    """Format logs as JSON"""
    
    def format(self, record):
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        # Add extra fields if present
        if hasattr(record, 'user_id'):
            log_data['user_id'] = record.user_id
        if hasattr(record, 'route'):
            log_data['route'] = record.route
        if hasattr(record, 'action'):
            log_data['action'] = record.action
        if hasattr(record, 'status_code'):
            log_data['status_code'] = record.status_code
        if hasattr(record, 'duration_ms'):
            log_data['duration_ms'] = record.duration_ms
        if hasattr(record, 'ip_address'):
            log_data['ip_address'] = record.ip_address
        
        return json.dumps(log_data)


def request_timing_middleware(app):
    """Middleware to track request timing"""
    
    @app.before_request
    def before_request():
        """Record request start time"""
        g.start_time = time.time()
        g.request_id = os.urandom(16).hex()
    
    @app.after_request
    def after_request(response):
        """Log request completion with timing"""
        if hasattr(g, 'start_time'):
            duration_ms = int((time.time() - g.start_time) * 1000)
            
            # Get user ID if authenticated
            user_id = None
            if hasattr(g, 'current_user') and g.current_user:
                user_id = g.current_user.id
            
            # Create log record
            log_data = {
                'request_id': g.request_id,
                'method': request.method,
                'route': request.path,
                'status_code': response.status_code,
                'duration_ms': duration_ms,
                'ip_address': request.remote_addr,
                'user_agent': request.user_agent.string if request.user_agent else None
            }
            
            if user_id:
                log_data['user_id'] = user_id
            
            # Log based on status code
            if response.status_code >= 500:
                app.logger.error(json.dumps(log_data))
            elif response.status_code >= 400:
                app.logger.warning(json.dumps(log_data))
            else:
                app.logger.info(json.dumps(log_data))
        
        return response
    
    return app
