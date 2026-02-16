import re
import html
import secrets
import hmac


class SecurityUtils:
    """Security utilities for input validation and sanitization"""
    
    @staticmethod
    def sanitize_input(text):
        """Sanitize user input to prevent XSS"""
        if not text:
            return text
        
        # HTML escape
        text = html.escape(str(text))
        
        # Remove potentially dangerous characters
        text = re.sub(r'[<>]', '', text)
        
        return text.strip()
    
    @staticmethod
    def validate_filename(filename):
        """Validate and sanitize filename"""
        if not filename:
            return False
        
        # Remove path traversal attempts
        filename = filename.replace('..', '').replace('/', '').replace('\\', '')
        
        # Check for valid characters
        if not re.match(r'^[a-zA-Z0-9_\-. ]+$', filename):
            return False
        
        return True
    
    @staticmethod
    def validate_file_extension(filename, allowed_extensions):
        """Check if file extension is allowed"""
        if '.' not in filename:
            return False
        
        extension = filename.rsplit('.', 1)[1].lower()
        return extension in allowed_extensions
    
    @staticmethod
    def generate_csrf_token():
        """Generate CSRF token"""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def validate_csrf_token(token, stored_token):
        """Validate CSRF token"""
        if not token or not stored_token:
            return False
        return hmac.compare_digest(token, stored_token)
    
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def is_safe_redirect_url(url):
        """Check if redirect URL is safe (no open redirect)"""
        if not url:
            return False
        
        # Only allow relative URLs
        if url.startswith('/') and not url.startswith('//'):
            return True
        
        return False
    
    @staticmethod
    def sanitize_sql_like(text):
        """Sanitize text for SQL LIKE queries"""
        if not text:
            return text
        
        # Escape special SQL LIKE characters
        text = text.replace('%', '\\%').replace('_', '\\_')
        return text


def validate_request_data(data, required_fields):
    """Validate that required fields are present in request data"""
    missing_fields = []
    
    for field in required_fields:
        if field not in data or not data[field]:
            missing_fields.append(field)
    
    if missing_fields:
        return False, f"Missing required fields: {', '.join(missing_fields)}"
    
    return True, None


def sanitize_dict(data):
    """Recursively sanitize dictionary values"""
    if isinstance(data, dict):
        return {k: sanitize_dict(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [sanitize_dict(item) for item in data]
    elif isinstance(data, str):
        return SecurityUtils.sanitize_input(data)
    else:
        return data
