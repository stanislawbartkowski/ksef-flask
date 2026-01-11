"""Pytest fixtures and configuration."""
import pytest
from flask import Flask
from flask.testing import FlaskClient

from app import create_app
from app.extensions import db
from app.models.user import User
from app.utils.auth import hash_password


@pytest.fixture(scope="function")
def app() -> Flask:
    """Create application for testing.
    
    Yields:
        Flask application configured for testing
    """
    app = create_app("testing")
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture(scope="function")
def client(app: Flask) -> FlaskClient:
    """Create test client.
    
    Args:
        app: Flask application
    
    Returns:
        Flask test client
    """
    return app.test_client()


@pytest.fixture(scope="function")
def test_user(app: Flask) -> User:
    """Create test user.
    
    Args:
        app: Flask application
    
    Returns:
        Created test user
    """
    with app.app_context():
        user = User(
            email="test@example.com",
            password_hash=hash_password("password123"),
            name="Test User",
            is_active=True
        )
        db.session.add(user)
        db.session.commit()
        
        # Refresh to get the ID
        db.session.refresh(user)
        
        return user


@pytest.fixture(scope="function")
def auth_headers(client: FlaskClient, test_user: User) -> dict:
    """Get authentication headers with valid JWT token.
    
    Args:
        client: Flask test client
        test_user: Test user fixture
    
    Returns:
        Dictionary with Authorization header
    """
    response = client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "password123"
        }
    )
    
    token = response.json["access_token"]
    
    return {"Authorization": f"Bearer {token}"}
