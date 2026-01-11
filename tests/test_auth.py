"""Tests for authentication endpoints."""
import pytest
from flask.testing import FlaskClient

from app.models.user import User


def test_register_success(client: FlaskClient) -> None:
    """Test successful user registration."""
    response = client.post(
        "/api/auth/register",
        json={
            "email": "newuser@example.com",
            "password": "securepassword123",
            "name": "New User"
        }
    )
    
    assert response.status_code == 201
    assert response.json["email"] == "newuser@example.com"
    assert response.json["name"] == "New User"
    assert "password" not in response.json


def test_register_duplicate_email(client: FlaskClient, test_user: User) -> None:
    """Test registration with existing email fails."""
    response = client.post(
        "/api/auth/register",
        json={
            "email": "test@example.com",
            "password": "password123",
            "name": "Duplicate User"
        }
    )
    
    assert response.status_code == 422
    assert response.json["error"] == "validation_error"


def test_login_success(client: FlaskClient, test_user: User) -> None:
    """Test successful login returns tokens."""
    response = client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "password123"
        }
    )
    
    assert response.status_code == 200
    assert "access_token" in response.json
    assert "refresh_token" in response.json
    assert response.json["token_type"] == "Bearer"


def test_login_invalid_credentials(client: FlaskClient, test_user: User) -> None:
    """Test login with invalid credentials fails."""
    response = client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "wrongpassword"
        }
    )
    
    assert response.status_code == 401
    assert response.json["error"] == "authentication_error"


def test_login_nonexistent_user(client: FlaskClient) -> None:
    """Test login with nonexistent email fails."""
    response = client.post(
        "/api/auth/login",
        json={
            "email": "nonexistent@example.com",
            "password": "password123"
        }
    )
    
    assert response.status_code == 401


def test_profile_authenticated(client: FlaskClient, auth_headers: dict) -> None:
    """Test profile endpoint with valid authentication."""
    response = client.get("/api/auth/profile", headers=auth_headers)
    
    assert response.status_code == 200
    assert response.json["email"] == "test@example.com"


def test_profile_unauthenticated(client: FlaskClient) -> None:
    """Test profile endpoint without authentication fails."""
    response = client.get("/api/auth/profile")
    
    assert response.status_code == 401


def test_refresh_token(client: FlaskClient, test_user: User) -> None:
    """Test token refresh endpoint."""
    # First login to get refresh token
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "password123"
        }
    )
    
    refresh_token = login_response.json["refresh_token"]
    
    # Use refresh token to get new access token
    response = client.post(
        "/api/auth/refresh",
        headers={"Authorization": f"Bearer {refresh_token}"}
    )
    
    assert response.status_code == 200
    assert "access_token" in response.json
