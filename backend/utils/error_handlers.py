"""
Global error handlers for Flask application
"""
import traceback
from flask import Flask
from werkzeug.exceptions import HTTPException
from sqlalchemy.exc import SQLAlchemyError
from .response import APIResponse
from .logger import get_logger

logger = get_logger(__name__)


def register_error_handlers(app: Flask):
    """Register all global error handlers"""
    
    @app.errorhandler(400)
    def bad_request(error):
        """Handle 400 Bad Request"""
        message = str(error.description) if hasattr(error, 'description') else "Bad request"
        logger.warning(f"Bad request: {message}")
        return APIResponse.bad_request(message)
    
    @app.errorhandler(401)
    def unauthorized(error):
        """Handle 401 Unauthorized"""
        message = str(error.description) if hasattr(error, 'description') else "Authentication required"
        logger.warning(f"Unauthorized access attempt: {message}")
        return APIResponse.unauthorized(message)
    
    @app.errorhandler(403)
    def forbidden(error):
        """Handle 403 Forbidden"""
        message = str(error.description) if hasattr(error, 'description') else "Access forbidden"
        logger.warning(f"Forbidden access: {message}")
        return APIResponse.forbidden(message)
    
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 Not Found"""
        message = str(error.description) if hasattr(error, 'description') else "Resource not found"
        logger.info(f"Resource not found: {message}")
        return APIResponse.not_found(message)
    
    @app.errorhandler(409)
    def conflict(error):
        """Handle 409 Conflict"""
        message = str(error.description) if hasattr(error, 'description') else "Resource conflict"
        logger.warning(f"Conflict: {message}")
        return APIResponse.conflict(message)
    
    @app.errorhandler(413)
    def request_entity_too_large(error):
        """Handle 413 Request Entity Too Large"""
        logger.warning("File upload too large")
        return APIResponse.error(
            "File size exceeds maximum allowed limit",
            status_code=413,
            error_code="FILE_TOO_LARGE"
        )
    
    @app.errorhandler(429)
    def too_many_requests(error):
        """Handle 429 Too Many Requests"""
        logger.warning("Rate limit exceeded")
        return APIResponse.error(
            "Too many requests. Please try again later",
            status_code=429,
            error_code="RATE_LIMIT_EXCEEDED"
        )
    
    @app.errorhandler(500)
    def internal_server_error(error):
        """Handle 500 Internal Server Error"""
        # Log full stack trace for debugging
        logger.error(f"Internal server error: {str(error)}")
        logger.error(traceback.format_exc())
        
        # Return generic message to user (don't expose internals)
        return APIResponse.internal_error(
            "An unexpected error occurred. Please try again later"
        )
    
    @app.errorhandler(SQLAlchemyError)
    def handle_database_error(error):
        """Handle database errors"""
        logger.error(f"Database error: {str(error)}")
        logger.error(traceback.format_exc())
        
        return APIResponse.internal_error(
            "A database error occurred. Please try again later"
        )
    
    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        """Handle all other HTTP exceptions"""
        logger.warning(f"HTTP exception {error.code}: {error.description}")
        
        return APIResponse.error(
            message=error.description or "An error occurred",
            status_code=error.code or 500,
            error_code=f"HTTP_{error.code}"
        )
    
    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        """Handle any unexpected errors"""
        logger.error(f"Unexpected error: {str(error)}")
        logger.error(traceback.format_exc())
        
        # In development, show more details
        if app.debug:
            return APIResponse.error(
                message=f"Unexpected error: {str(error)}",
                errors=[traceback.format_exc()],
                status_code=500,
                error_code="UNEXPECTED_ERROR"
            )
        
        # In production, generic message
        return APIResponse.internal_error(
            "An unexpected error occurred. Please contact support if this persists"
        )
