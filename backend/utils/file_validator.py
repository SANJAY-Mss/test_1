"""
MIME type validation and file security
"""
import magic
import os
from utils.logger import get_logger

logger = get_logger(__name__)


class FileValidator:
    """Enhanced file validation with MIME type checking"""
    
    # Allowed MIME types and their corresponding extensions
    ALLOWED_TYPES = {
        'application/pdf': ['.pdf'],
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
        'application/msword': ['.doc']
    }
    
    @staticmethod
    def validate_file(file_path, declared_extension):
        """
        Validate file MIME type matches extension
        
        Args:
            file_path: Path to uploaded file
            declared_extension: File extension from filename (e.g., '.pdf')
        
        Returns:
            tuple: (is_valid, error_message)
        """
        try:
            # Get MIME type using python-magic
            mime = magic.Magic(mime=True)
            detected_mime = mime.from_file(file_path)
            
            logger.info(f"File MIME type detected: {detected_mime} for extension: {declared_extension}")
            
            # Check if MIME type is allowed
            if detected_mime not in FileValidator.ALLOWED_TYPES:
                return False, f"File type not allowed: {detected_mime}"
            
            # Check if extension matches MIME type
            allowed_extensions = FileValidator.ALLOWED_TYPES[detected_mime]
            if declared_extension.lower() not in allowed_extensions:
                return False, f"File extension mismatch: {declared_extension} does not match MIME type {detected_mime}"
            
            return True, None
            
        except Exception as e:
            logger.error(f"MIME validation error: {str(e)}")
            return False, f"File validation failed: {str(e)}"
    
    @staticmethod
    def validate_file_size(file_size, max_size=10485760):
        """
        Validate file size
        
        Args:
            file_size: Size in bytes
            max_size: Maximum allowed size in bytes (default 10MB)
        
        Returns:
            tuple: (is_valid, error_message)
        """
        if file_size > max_size:
            max_mb = max_size // 1048576
            return False, f"File too large. Maximum size: {max_mb}MB"
        
        if file_size < 100:
            return False, "File is too small or empty"
        
        return True, None


class VirusScanInterface:
    """
    Interface for virus scanning integration
    
    This provides a clean abstraction for future virus scanning integration.
    Implementations can use ClamAV, VirusTotal API, or other scanning services.
    """
    
    @staticmethod
    def scan_file(file_path):
        """
        Scan file for viruses
        
        Args:
            file_path: Path to file to scan
        
        Returns:
            dict: {
                'scanned': bool,
                'clean': bool,
                'scanner': str,
                'threats': list,
                'scan_time_ms': int
            }
        """
        # This is an interface - actual implementation would integrate with scanning service
        # For now, we log that scanning is not configured
        logger.info(f"Virus scan requested for {file_path} - no scanner configured")
        
        return {
            'scanned': False,
            'clean': None,
            'scanner': 'none',
            'threats': [],
            'scan_time_ms': 0,
            'message': 'Virus scanning not configured'
        }
    
    @staticmethod
    def is_scanner_available():
        """Check if virus scanner is available"""
        return False
