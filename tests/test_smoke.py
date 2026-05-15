"""Smoke tests — basic server and routing checks."""
import pytest


class TestSmoke:
    """Basic availability tests for key routes."""

    def test_login_page_returns_200(self, client):
        """GET /auth/login should return 200."""
        response = client.get('/auth/login')
        assert response.status_code == 200

    def test_root_redirects_when_anonymous(self, client):
        """GET / should redirect (302) anonymous users to login."""
        response = client.get('/')
        assert response.status_code == 302

    def test_dashboard_redirects_when_anonymous(self, client):
        """GET /auth/dashboard should redirect (302) anonymous users."""
        response = client.get('/auth/dashboard')
        assert response.status_code == 302

    def test_nonexistent_route_returns_404(self, client):
        """GET /nonexistent should return 404."""
        response = client.get('/nonexistent')
        assert response.status_code == 404
