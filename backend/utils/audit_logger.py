"""
Audit logging for security events
"""
import json
from datetime import datetime
from utils.logger import get_logger

audit_logger = get_logger('audit')


class AuditLogger:
    """Centralized audit logging for security events"""
    
    @staticmethod
    def log_login_success(user_id, email, ip_address):
        """Log successful login"""
        audit_logger.info(json.dumps({
            'event': 'login_success',
            'user_id': user_id,
            'email': email,
            'ip_address': ip_address,
            'timestamp': datetime.utcnow().isoformat()
        }))
    
    @staticmethod
    def log_login_failure(email, ip_address, reason='invalid_credentials'):
        """Log failed login attempt"""
        audit_logger.warning(json.dumps({
            'event': 'login_failure',
            'email': email,
            'ip_address': ip_address,
            'reason': reason,
            'timestamp': datetime.utcnow().isoformat()
        }))
    
    @staticmethod
    def log_account_locked(user_id, email, ip_address, failed_attempts):
        """Log account lockout"""
        audit_logger.warning(json.dumps({
            'event': 'account_locked',
            'user_id': user_id,
            'email': email,
            'ip_address': ip_address,
            'failed_attempts': failed_attempts,
            'lock_duration_minutes': 15,
            'timestamp': datetime.utcnow().isoformat()
        }))
    
    @staticmethod
    def log_registration(user_id, email, ip_address):
        """Log new user registration"""
        audit_logger.info(json.dumps({
            'event': 'user_registration',
            'user_id': user_id,
            'email': email,
            'ip_address': ip_address,
            'timestamp': datetime.utcnow().isoformat()
        }))
    
    @staticmethod
    def log_file_upload(user_id, filename, file_size, ip_address):
        """Log file upload"""
        audit_logger.info(json.dumps({
            'event': 'file_upload',
            'user_id': user_id,
            'filename': filename,
            'file_size': file_size,
            'ip_address': ip_address,
            'timestamp': datetime.utcnow().isoformat()
        }))
    
    @staticmethod
    def log_background_task_failure(report_id, error_message):
        """Log background task failure"""
        audit_logger.error(json.dumps({
            'event': 'background_task_failure',
            'report_id': report_id,
            'error_message': error_message,
            'timestamp': datetime.utcnow().isoformat()
        }))
