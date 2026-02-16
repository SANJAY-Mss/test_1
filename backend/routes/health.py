"""
Health and monitoring endpoints
"""
from flask import Blueprint, jsonify, current_app
from models import db
from services.gemini_service import GeminiService
import time

health_bp = Blueprint('health', __name__, url_prefix='/api')


@health_bp.route('/health', methods=['GET'])
def health_check():
    """Basic liveness check"""
    return jsonify({
        'status': 'healthy',
        'timestamp': time.time()
    }), 200


@health_bp.route('/readiness', methods=['GET'])
def readiness_check():
    """Readiness check - verify dependencies"""
    checks = {
        'database': False,
        'gemini_api': False
    }
    
    # Check database connectivity
    try:
        db.session.execute('SELECT 1')
        checks['database'] = True
    except Exception as e:
        current_app.logger.error(f"Database health check failed: {str(e)}")
    
    # Check Gemini API (lightweight check)
    try:
        gemini = GeminiService()
        if gemini.get_prompt_version():
            checks['gemini_api'] = True
    except Exception as e:
        current_app.logger.error(f"Gemini API health check failed: {str(e)}")
    
    # Overall status
    all_healthy = all(checks.values())
    status_code = 200 if all_healthy else 503
    
    return jsonify({
        'status': 'ready' if all_healthy else 'not_ready',
        'checks': checks,
        'timestamp': time.time()
    }), status_code


@health_bp.route('/version', methods=['GET'])
def version_info():
    """Return application version"""
    version = current_app.config.get('APP_VERSION', '1.0.0')
    build = current_app.config.get('BUILD_NUMBER', 'dev')
    
    return jsonify({
        'version': version,
        'build': build,
        'environment': current_app.config.get('ENV', 'development')
    }), 200
