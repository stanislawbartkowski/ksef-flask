"""Tests for invoice endpoints."""
import pytest
from datetime import date
from flask.testing import FlaskClient

from app.models.invoice import Invoice
from app.extensions import db


@pytest.fixture
def sample_invoice_data() -> dict:
    """Sample invoice data for testing."""
    return {
        "invoice_number": "FV/2026/001",
        "seller_nip": "5260250995",  # Valid test NIP
        "buyer_nip": "1234567890",
        "issue_date": date.today().isoformat(),
        "net_amount": "1000.00",
        "vat_amount": "230.00",
        "gross_amount": "1230.00"
    }


def test_create_invoice_success(
    client: FlaskClient, 
    auth_headers: dict,
    sample_invoice_data: dict
) -> None:
    """Test successful invoice creation."""
    response = client.post(
        "/api/invoices/",
        json=sample_invoice_data,
        headers=auth_headers
    )
    
    assert response.status_code == 201
    assert response.json["invoice_number"] == "FV/2026/001"
    assert response.json["status"] == "draft"


def test_create_invoice_unauthenticated(
    client: FlaskClient,
    sample_invoice_data: dict
) -> None:
    """Test invoice creation without authentication fails."""
    response = client.post(
        "/api/invoices/",
        json=sample_invoice_data
    )
    
    assert response.status_code == 401


def test_create_invoice_invalid_nip(
    client: FlaskClient,
    auth_headers: dict,
    sample_invoice_data: dict
) -> None:
    """Test invoice creation with invalid NIP fails."""
    sample_invoice_data["seller_nip"] = "1234567891"  # Invalid checksum
    
    response = client.post(
        "/api/invoices/",
        json=sample_invoice_data,
        headers=auth_headers
    )
    
    assert response.status_code == 422


def test_list_invoices(
    client: FlaskClient,
    auth_headers: dict,
    sample_invoice_data: dict
) -> None:
    """Test listing user invoices."""
    # Create some invoices
    for i in range(3):
        data = sample_invoice_data.copy()
        data["invoice_number"] = f"FV/2026/00{i+1}"
        client.post("/api/invoices/", json=data, headers=auth_headers)
    
    response = client.get("/api/invoices/", headers=auth_headers)
    
    assert response.status_code == 200
    assert len(response.json["items"]) == 3
    assert "pagination" in response.json


def test_list_invoices_pagination(
    client: FlaskClient,
    auth_headers: dict,
    sample_invoice_data: dict
) -> None:
    """Test invoice listing with pagination."""
    # Create 5 invoices
    for i in range(5):
        data = sample_invoice_data.copy()
        data["invoice_number"] = f"FV/2026/00{i+1}"
        client.post("/api/invoices/", json=data, headers=auth_headers)
    
    response = client.get(
        "/api/invoices/?page=1&per_page=2",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    assert len(response.json["items"]) == 2
    assert response.json["pagination"]["total_items"] == 5
    assert response.json["pagination"]["has_next"] is True


def test_get_invoice_detail(
    client: FlaskClient,
    auth_headers: dict,
    sample_invoice_data: dict
) -> None:
    """Test getting invoice details."""
    # Create invoice
    create_response = client.post(
        "/api/invoices/",
        json=sample_invoice_data,
        headers=auth_headers
    )
    invoice_id = create_response.json["id"]
    
    response = client.get(
        f"/api/invoices/{invoice_id}",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    assert response.json["id"] == invoice_id


def test_get_invoice_not_found(
    client: FlaskClient,
    auth_headers: dict
) -> None:
    """Test getting nonexistent invoice returns 404."""
    response = client.get(
        "/api/invoices/99999",
        headers=auth_headers
    )
    
    assert response.status_code == 404


def test_update_invoice(
    client: FlaskClient,
    auth_headers: dict,
    sample_invoice_data: dict
) -> None:
    """Test updating draft invoice."""
    # Create invoice
    create_response = client.post(
        "/api/invoices/",
        json=sample_invoice_data,
        headers=auth_headers
    )
    invoice_id = create_response.json["id"]
    
    # Update invoice
    response = client.put(
        f"/api/invoices/{invoice_id}",
        json={"invoice_number": "FV/2026/001-UPDATED"},
        headers=auth_headers
    )
    
    assert response.status_code == 200
    assert response.json["invoice_number"] == "FV/2026/001-UPDATED"


def test_delete_invoice(
    client: FlaskClient,
    auth_headers: dict,
    sample_invoice_data: dict
) -> None:
    """Test deleting draft invoice."""
    # Create invoice
    create_response = client.post(
        "/api/invoices/",
        json=sample_invoice_data,
        headers=auth_headers
    )
    invoice_id = create_response.json["id"]
    
    # Delete invoice
    response = client.delete(
        f"/api/invoices/{invoice_id}",
        headers=auth_headers
    )
    
    assert response.status_code == 204
    
    # Verify deletion
    get_response = client.get(
        f"/api/invoices/{invoice_id}",
        headers=auth_headers
    )
    assert get_response.status_code == 404
