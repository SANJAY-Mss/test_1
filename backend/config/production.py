"""
Production environment configuration
"""
from .base import BaseConfig


class ProductionConfig(BaseConfig):
    """Production configuration"""
    
    DEBUG = False
    TESTING = False
    
    # Logging
    LOG_LEVEL = 'WARNING'
    
    # JWT - strict security
    JWT_COOKIE_SECURE = True  # Requires HTTPS
    JWT_COOKIE_CSRF_PROTECT = True
    JWT_COOKIE_HTTPONLY = True
    
    # Database - no SQL echo
    SQLALCHEMY_ECHO = False
    
    # Security - stricter settings
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Strict'
    
    # CORS - must be explicitly configured
    # CORS_ORIGINS should be set via environment variable
