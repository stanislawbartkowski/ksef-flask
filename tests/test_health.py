"""Tests for health check endpoints."""
import pytest
from flask.testing import FlaskClient


def test_health_check(client: FlaskClient) -> None:
    """Test health check endpoint returns healthy status."""
    response = client.get("/api/health/")
    
    assert response.status_code == 200
    assert response.json["status"] == "healthy"
    assert response.json["service"] == "ksef-flask"


def test_readiness_check(client: FlaskClient) -> None:
    """Test readiness check endpoint returns ready status."""
    response = client.get("/api/health/ready")
    
    assert response.status_code == 200
    assert response.json["status"] == "ready"
