"""
Configuration validation on application startup
"""
import os
import sys
from typing import List, Tuple


class ConfigValidator:
    """Validates required configuration on startup"""
    
    @staticmethod
    def validate_all() -> Tuple[bool, List[str]]:
        """
        Validate all required configuration
        Returns: (is_valid, list_of_errors)
        """
        errors = []
        
        # Required environment variables
        required_vars = {
            'DATABASE_URL': ConfigValidator._validate_database_url,
            'JWT_SECRET': ConfigValidator._validate_jwt_secret,
            'GEMINI_API_KEY': ConfigValidator._validate_gemini_key,
        }
        
        for var_name, validator_func in required_vars.items():
            value = os.getenv(var_name)
            if not value:
                errors.append(f"[X] {var_name} is not set")
            else:
                error = validator_func(value)
                if error:
                    errors.append(f"[X] {var_name}: {error}")
        
        # Optional but validated variables
        max_file_size = os.getenv('MAX_FILE_SIZE')
        if max_file_size:
            error = ConfigValidator._validate_max_file_size(max_file_size)
            if error:
                errors.append(f"[X] MAX_FILE_SIZE: {error}")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def _validate_database_url(value: str) -> str:
        """Validate DATABASE_URL format"""
        if not value.startswith(('postgresql://', 'postgresql+psycopg://')):
            return "Must start with 'postgresql://' or 'postgresql+psycopg://'"
        
        if '@' not in value or '/' not in value.split('@')[1]:
            return "Invalid format. Expected: postgresql://user:pass@host:port/dbname"
        
        return ""
    
    @staticmethod
    def _validate_jwt_secret(value: str) -> str:
        """Validate JWT_SECRET strength"""
        if len(value) < 32:
            return "Must be at least 32 characters long for security"
        
        if value in ['dev-secret-key-change-in-production', 
                     'your-secret-key-here',
                     'change-me']:
            return "Using default/placeholder secret key is not allowed"
        
        return ""
    
    @staticmethod
    def _validate_gemini_key(value: str) -> str:
        """Validate GEMINI_API_KEY format"""
        if value in ['your-gemini-api-key-here', 'change-me', 'placeholder']:
            return "Using placeholder API key is not allowed"
        
        if not value.startswith('AIza'):
            return "Invalid format. Gemini API keys typically start with 'AIza'"
        
        if len(value) < 30:
            return "API key seems too short. Please verify it's correct"
        
        return ""
    
    @staticmethod
    def _validate_max_file_size(value: str) -> str:
        """Validate MAX_FILE_SIZE format"""
        try:
            size = int(value)
            if size <= 0:
                return "Must be a positive integer"
            if size > 52428800:  # 50MB
                return "Maximum allowed is 50MB (52428800 bytes)"
        except ValueError:
            return "Must be a valid integer (bytes)"
        
        return ""
    
    @staticmethod
    def fail_fast(errors: List[str]):
        """Print errors and exit application"""
        print("\n" + "="*70)
        print("CONFIGURATION VALIDATION FAILED")
        print("="*70)
        print("\nThe application cannot start due to configuration errors:\n")
        
        for error in errors:
            print(f"  {error}")
        
        print("\n" + "="*70)
        print("Please check your .env file and fix the above issues")
        print("="*70 + "\n")
        
        sys.exit(1)


def validate_config_on_startup():
    """Run configuration validation and fail fast if invalid"""
    is_valid, errors = ConfigValidator.validate_all()
    
    if not is_valid:
        ConfigValidator.fail_fast(errors)
    else:
        print("[OK] Configuration validation passed")
