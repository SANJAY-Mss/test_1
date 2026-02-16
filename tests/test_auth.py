"""
Authentication tests
"""
import pytest
from backend.models.user import User
from backend.models import db


class TestRegistration:
    """Test user registration"""
    
    def test_register_success(self, client):
        """Test successful registration"""
        response = client.post('/api/auth/register', json={
            'email': 'newuser@example.com',
            'full_name': 'New User',
            'password': 'SecurePass123'
        })
        
        assert response.status_code == 201
        data = response.get_json()
        assert 'access_token' in data
        assert data['user']['email'] == 'newuser@example.com'
    
    def test_register_duplicate_email(self, client, test_user):
        """Test registration with duplicate email"""
        response = client.post('/api/auth/register', json={
            'email': 'test@example.com',
            'full_name': 'Another User',
            'password': 'SecurePass123'
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'already registered' in data['message'].lower()
    
    def test_register_weak_password(self, client):
        """Test registration with weak password"""
        response = client.post('/api/auth/register', json={
            'email': 'newuser@example.com',
            'full_name': 'New User',
            'password': 'weak'
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'password' in data['message'].lower()


class TestLogin:
    """Test user login"""
    
    def test_login_success(self, client, test_user):
        """Test successful login"""
        response = client.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'TestPassword123'
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'access_token' in data
        assert data['user']['email'] == 'test@example.com'
    
    def test_login_wrong_password(self, client, test_user):
        """Test login with wrong password"""
        response = client.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'WrongPassword'
        })
        
        assert response.status_code == 401
        data = response.get_json()
        assert 'invalid' in data['error'].lower()
    
    def test_login_nonexistent_user(self, client):
        """Test login with nonexistent user"""
        response = client.post('/api/auth/login', json={
            'email': 'nonexistent@example.com',
            'password': 'SomePassword123'
        })
        
        assert response.status_code == 401


class TestAccountLockout:
    """Test account lockout mechanism"""
    
    def test_lockout_after_failed_attempts(self, client, test_user, db_session):
        """Test account locks after 5 failed attempts"""
        # Make 5 failed login attempts
        for i in range(5):
            response = client.post('/api/auth/login', json={
                'email': 'test@example.com',
                'password': 'WrongPassword'
            })
            
            if i < 4:
                assert response.status_code == 401
            else:
                # 5th attempt should lock the account
                assert response.status_code == 403
                data = response.get_json()
                assert 'locked' in data['error'].lower()
        
        # Verify subsequent login attempts are blocked
        response = client.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'TestPassword123'  # Even correct password
        })
        
        assert response.status_code == 403
        data = response.get_json()
        assert 'locked' in data['error'].lower()
    
    def test_successful_login_resets_counter(self, client, test_user, db_session):
        """Test successful login resets failed attempts"""
        # Make 2 failed attempts
        for _ in range(2):
            client.post('/api/auth/login', json={
                'email': 'test@example.com',
                'password': 'WrongPassword'
            })
        
        # Successful login
        response = client.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'TestPassword123'
        })
        
        assert response.status_code == 200
        
        # Verify counter was reset
        user = db_session.query(User).filter_by(email='test@example.com').first()
        assert user.failed_login_attempts == 0
        assert user.locked_until is None


class TestProtectedEndpoints:
    """Test protected endpoint access"""
    
    def test_access_without_token(self, client):
        """Test accessing protected endpoint without token"""
        response = client.get('/api/reports/history')
        assert response.status_code == 401
    
    def test_access_with_valid_token(self, client, auth_headers):
        """Test accessing protected endpoint with valid token"""
        response = client.get('/api/reports/history', headers=auth_headers)
        assert response.status_code == 200
    
    def test_access_with_invalid_token(self, client):
        """Test accessing protected endpoint with invalid token"""
        headers = {'Authorization': 'Bearer invalid-token'}
        response = client.get('/api/reports/history', headers=headers)
        assert response.status_code == 422  # Invalid token format
