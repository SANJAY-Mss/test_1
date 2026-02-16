"""
Pytest configuration and fixtures
"""
import pytest
import os
from backend.app import create_app
from backend.models import db
from backend.models.user import User
from backend.models.report import Report


@pytest.fixture(scope='session')
def app():
    """Create application for testing"""
    os.environ['TESTING'] = 'True'
    os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
    os.environ['JWT_SECRET_KEY'] = 'test-secret-key-for-testing-only'
    os.environ['GEMINI_API_KEY'] = 'test-gemini-key'
    
    app = create_app('testing')
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture(scope='function')
def client(app):
    """Create test client"""
    return app.test_client()


@pytest.fixture(scope='function')
def db_session(app):
    """Create database session for tests"""
    with app.app_context():
        yield db.session
        db.session.rollback()


@pytest.fixture
def test_user(db_session):
    """Create test user"""
    user = User(
        email='test@example.com',
        full_name='Test User'
    )
    user.set_password('TestPassword123')
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def auth_headers(client, test_user):
    """Get authentication headers"""
    response = client.post('/api/auth/login', json={
        'email': 'test@example.com',
        'password': 'TestPassword123'
    })
    data = response.get_json()
    token = data['access_token']
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture
def test_report(db_session, test_user):
    """Create test report"""
    report = Report(
        user_id=test_user.id,
        filename='test_report.pdf',
        file_path='/tmp/test_report.pdf',
        file_size=1024,
        status='completed',
        compliance_score=85.5,
        grammar_score=90.0,
        formatting_score=88.0
    )
    db_session.add(report)
    db_session.commit()
    return report


@pytest.fixture
def mock_gemini_response():
    """Mock Gemini API response"""
    return {
        'compliance_score': 85.5,
        'grammar_score': 90.0,
        'formatting_score': 88.0,
        'errors': [
            {
                'severity': 'high',
                'description': 'Missing abstract section',
                'page_number': 1,
                'suggestion': 'Add an abstract at the beginning'
            }
        ],
        'suggestions': [
            {
                'priority': 'high',
                'description': 'Improve introduction clarity',
                'category': 'content'
            }
        ]
    }
