"""
Development environment configuration
"""
from .base import BaseConfig


class DevelopmentConfig(BaseConfig):
    """Development configuration"""
    
    DEBUG = True
    TESTING = False
    
    # Application version
    APP_VERSION = '1.0.0'
    BUILD_NUMBER = 'dev'
    ENV = 'development'
    
    # Logging
    LOG_LEVEL = 'DEBUG'
    LOG_DIR = './logs'
    
    # CORS - permissive for local development
    CORS_ORIGINS = ['http://localhost:8080', 'http://127.0.0.1:8080']
    
    # JWT - less strict for development
    JWT_COOKIE_SECURE = False
    JWT_COOKIE_CSRF_PROTECT = False
    
    # Database - show SQL queries
    SQLALCHEMY_ECHO = True
