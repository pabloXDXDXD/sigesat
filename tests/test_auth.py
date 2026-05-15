"""Authentication tests — login success and failure."""
import pytest
from flask import session
from app import db
from app.models import Usuario
from werkzeug.security import generate_password_hash


@pytest.fixture(autouse=True)
def setup_user(app):
    """Create a test admin user before each test."""
    with app.app_context():
        user = Usuario(
            username='admin',
            password_hash=generate_password_hash('admin123'),
            rol='mercadotecnia'
        )
        db.session.add(user)
        db.session.commit()
        yield
        db.session.rollback()
        # Clean up
        Usuario.query.delete()
        db.session.commit()


class TestAuth:
    """Tests for the authentication flow."""

    def test_login_success_redirects(self, client):
        """POST /auth/login with valid credentials should redirect (302) to dashboard."""
        response = client.post('/auth/login', data={
            'username': 'admin',
            'password': 'admin123',
        })
        assert response.status_code == 302

    def test_login_success_sets_session(self, client):
        """POST /auth/login should set the user_id in the session."""
        with client:
            client.post('/auth/login', data={
                'username': 'admin',
                'password': 'admin123',
            })
            assert session.get('_user_id') is not None

    def test_login_failure_returns_200_with_error(self, client):
        """POST /auth/login with wrong password should return 200 with error flash."""
        response = client.post('/auth/login', data={
            'username': 'admin',
            'password': 'wrongpassword',
        })
        assert response.status_code == 200
        assert b'incorrectos' in response.data

    def test_login_failure_nonexistent_user(self, client):
        """POST /auth/login with unknown user should return 200 with error flash."""
        response = client.post('/auth/login', data={
            'username': 'unknown',
            'password': 'somepass',
        })
        assert response.status_code == 200
        assert b'incorrectos' in response.data
