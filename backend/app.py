"""
ReportGuard Flask Application
Production-grade SaaS application with database migrations, 
async processing, and comprehensive error handling
"""
import os
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()
from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from models import db
from utils.logger import setup_logger
from utils.config_validator import validate_config_on_startup
from utils.error_handlers import register_error_handlers
from utils.response import APIResponse
from utils.structured_logging import setup_logging, request_timing_middleware


# Initialize Flask-Migrate
migrate = Migrate()


def create_app(config_name=None):
    """
    Application factory with environment-based configuration
    
    Args:
        config_name: Environment name (development/production)
                    If None, reads from FLASK_ENV environment variable
    """
    # Validate configuration before starting
    validate_config_on_startup()
    
    app = Flask(__name__)
    
    # Determine environment
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    # Load environment-specific configuration
    if config_name == 'production':
        from config.production import ProductionConfig
        app.config.from_object(ProductionConfig)
    else:
        from config.development import DevelopmentConfig
        app.config.from_object(DevelopmentConfig)
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Setup CORS
    CORS(app, 
         origins=app.config['CORS_ORIGINS'], 
         supports_credentials=True,
         allow_headers=['Content-Type', 'Authorization'])
    
    # Setup JWT
    jwt = JWTManager(app)
    
    # Setup structured logging with rotation
    setup_logging(app)
    
    # Setup request timing middleware
    request_timing_middleware(app)
    
    app.logger.info(f"Starting ReportGuard in {config_name} mode")
    
    # Register error handlers
    register_error_handlers(app)
    
    # Register blueprints
    from routes.auth import auth_bp
    from routes.reports import reports_bp
    from routes.chat import chat_bp
    from routes.health import health_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(health_bp)
    
    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """Health check endpoint for monitoring"""
        try:
            # Test database connection
            db.session.execute(db.text('SELECT 1'))
            db_status = 'healthy'
        except Exception as e:
            app.logger.error(f"Database health check failed: {str(e)}")
            db_status = 'unhealthy'
        
        return APIResponse.success({
            'service': 'ReportGuard API',
            'version': '2.0.0',
            'environment': config_name,
            'database': db_status
        })
    
    # Readiness probe
    @app.route('/api/ready', methods=['GET'])
    def readiness_check():
        """Readiness probe for deployment"""
        return APIResponse.success({
            'ready': True,
            'service': 'ReportGuard API'
        })
    
    # Root endpoint
    @app.route('/', methods=['GET'])
    def root():
        """API information endpoint"""
        return APIResponse.success({
            'service': 'ReportGuard API',
            'version': '2.0.0',
            'documentation': '/api/docs',
            'endpoints': {
                'auth': '/api/auth',
                'reports': '/api/reports',
                'chat': '/api/chat',
                'health': '/api/health'
            }
        })
    
    return app


if __name__ == '__main__':
    # Get environment
    env = os.getenv('FLASK_ENV', 'development')
    
    # Create app
    app = create_app(env)
    
    # Run app
    port = int(os.getenv('PORT', 5000))
    debug = app.config.get('DEBUG', False)
    
    app.logger.info(f"Starting server on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)
