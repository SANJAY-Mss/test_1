"""
Standardized API response formatting
"""
from typing import Any, Dict, List, Optional
from flask import jsonify


class APIResponse:
    """Standardized API response envelope"""
    
    @staticmethod
    def success(
        data: Any = None,
        message: str = "Success",
        status_code: int = 200,
        meta: Optional[Dict] = None
    ):
        """
        Standard success response
        
        Args:
            data: Response data
            message: Human-readable success message
            status_code: HTTP status code
            meta: Additional metadata (pagination, etc.)
        """
        response = {
            "success": True,
            "message": message,
            "data": data if data is not None else {},
        }
        
        if meta:
            response["meta"] = meta
        
        return jsonify(response), status_code
    
    @staticmethod
    def error(
        message: str = "An error occurred",
        errors: Optional[List[str]] = None,
        status_code: int = 400,
        error_code: Optional[str] = None
    ):
        """
        Standard error response
        
        Args:
            message: Human-readable error message
            errors: List of specific error details
            status_code: HTTP status code
            error_code: Machine-readable error code
        """
        response = {
            "success": False,
            "message": message,
            "data": {},
            "errors": errors if errors else []
        }
        
        if error_code:
            response["error_code"] = error_code
        
        return jsonify(response), status_code
    
    @staticmethod
    def paginated(
        data: List,
        page: int,
        per_page: int,
        total: int,
        message: str = "Success"
    ):
        """
        Paginated response
        
        Args:
            data: List of items for current page
            page: Current page number
            per_page: Items per page
            total: Total number of items
            message: Success message
        """
        total_pages = (total + per_page - 1) // per_page
        
        meta = {
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": total,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_prev": page > 1
            }
        }
        
        return APIResponse.success(
            data=data,
            message=message,
            meta=meta
        )
    
    @staticmethod
    def created(data: Any = None, message: str = "Resource created successfully"):
        """Standard 201 Created response"""
        return APIResponse.success(data, message, 201)
    
    @staticmethod
    def no_content(message: str = "Operation completed successfully"):
        """Standard 204 No Content response"""
        return APIResponse.success(None, message, 204)
    
    @staticmethod
    def bad_request(message: str = "Bad request", errors: Optional[List[str]] = None):
        """Standard 400 Bad Request response"""
        return APIResponse.error(message, errors, 400, "BAD_REQUEST")
    
    @staticmethod
    def unauthorized(message: str = "Unauthorized"):
        """Standard 401 Unauthorized response"""
        return APIResponse.error(message, None, 401, "UNAUTHORIZED")
    
    @staticmethod
    def forbidden(message: str = "Forbidden"):
        """Standard 403 Forbidden response"""
        return APIResponse.error(message, None, 403, "FORBIDDEN")
    
    @staticmethod
    def not_found(message: str = "Resource not found"):
        """Standard 404 Not Found response"""
        return APIResponse.error(message, None, 404, "NOT_FOUND")
    
    @staticmethod
    def conflict(message: str = "Resource conflict"):
        """Standard 409 Conflict response"""
        return APIResponse.error(message, None, 409, "CONFLICT")
    
    @staticmethod
    def internal_error(message: str = "Internal server error"):
        """Standard 500 Internal Server Error response"""
        return APIResponse.error(message, None, 500, "INTERNAL_ERROR")
