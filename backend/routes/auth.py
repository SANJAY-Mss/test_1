from flask import Blueprint, request, jsonify
from models import User, db
from flask_jwt_extended import create_access_token, create_refresh_token
from utils.security import SecurityUtils, validate_request_data, sanitize_dict
from utils.rate_limiter import rate_limit
from utils.audit_logger import AuditLogger
from sqlalchemy.exc import IntegrityError

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/register', methods=['POST'])
@rate_limit(max_per_minute=5, max_per_hour=20)
def register():
    """Register a new user"""
    try:
        data = request.get_json()
        
        # Validate required fields
        valid, error = validate_request_data(data, ['email', 'password', 'full_name'])
        if not valid:
            return jsonify({'error': error}), 400
        
        # Sanitize inputs
        email = SecurityUtils.sanitize_input(data['email']).lower()
        full_name = SecurityUtils.sanitize_input(data['full_name'])
        password = data['password']
        
        # Validate email format
        if not SecurityUtils.validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Validate password strength
        if not User.validate_password_strength(password):
            return jsonify({
                'error': 'Password must be at least 8 characters with uppercase, lowercase, and number'
            }), 400
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return jsonify({'error': 'Email already registered'}), 409
        
        # Create new user
        try:
            new_user = User(email=email, password=password, full_name=full_name)
            db.session.add(new_user)
            db.session.commit()
            
            # Log registration
            ip_address = request.remote_addr or 'unknown'
            AuditLogger.log_registration(new_user.id, email, ip_address)
            
            # Generate tokens
            access_token = create_access_token(identity=new_user.id)
            refresh_token = create_refresh_token(identity=new_user.id)
            
            return jsonify({
                'message': 'User registered successfully',
                'user': new_user.to_dict(),
                'access_token': access_token,
                'refresh_token': refresh_token
            }), 201
            
        except ValueError as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 400
        except IntegrityError:
            db.session.rollback()
            return jsonify({'error': 'Email already registered'}), 409
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Registration failed', 'details': str(e)}), 500


@auth_bp.route('/login', methods=['POST'])
@rate_limit(max_per_minute=10, max_per_hour=50)
def login():
    """Login user and return JWT tokens"""
    try:
        data = request.get_json()
        
        # Validate required fields
        valid, error = validate_request_data(data, ['email', 'password'])
        if not valid:
            return jsonify({'error': error}), 400
        
        # Sanitize email
        email = SecurityUtils.sanitize_input(data['email']).lower()
        password = data['password']
        
        ip_address = request.remote_addr or 'unknown'
        
        # Find user
        user = User.query.filter_by(email=email).first()
        
        if not user:
            AuditLogger.log_login_failure(email, ip_address, 'user_not_found')
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Check if account is locked
        if user.is_locked():
            AuditLogger.log_login_failure(email, ip_address, 'account_locked')
            return jsonify({
                'error': 'Account is temporarily locked due to multiple failed login attempts. Please try again later.'
            }), 403
        
        # Verify password
        if not user.check_password(password):
            user.record_failed_login()
            db.session.commit()
            
            # Check if account just got locked
            if user.is_locked():
                AuditLogger.log_account_locked(user.id, email, ip_address, user.failed_login_attempts)
                return jsonify({
                    'error': 'Account locked due to multiple failed login attempts. Please try again in 15 minutes.'
                }), 403
            
            AuditLogger.log_login_failure(email, ip_address, 'invalid_password')
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Successful login
        user.record_successful_login()
        db.session.commit()
        
        AuditLogger.log_login_success(user.id, email, ip_address)
        
        # Generate tokens
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)
        
        return jsonify({
            'message': 'Login successful',
            'user': user.to_dict(),
            'access_token': access_token,
            'refresh_token': refresh_token
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Login failed', 'details': str(e)}), 500


@auth_bp.route('/refresh', methods=['POST'])
def refresh():
    """Refresh access token using refresh token"""
    try:
        from flask_jwt_extended import jwt_required, get_jwt_identity
        
        @jwt_required(refresh=True)
        def _refresh():
            current_user_id = get_jwt_identity()
            access_token = create_access_token(identity=current_user_id)
            return jsonify({'access_token': access_token}), 200
        
        return _refresh()
        
    except Exception as e:
        return jsonify({'error': 'Token refresh failed', 'details': str(e)}), 401


@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    """Get current user information"""
    try:
        from utils.auth_middleware import token_required
        
        @token_required
        def _get_user(current_user):
            return jsonify({'user': current_user.to_dict()}), 200
        
        return _get_user()
        
    except Exception as e:
        return jsonify({'error': 'Failed to get user info', 'details': str(e)}), 500
