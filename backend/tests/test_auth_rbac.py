"""
Shiksha Nigrani - Authentication & Role-Based Access Control Tests
"""
from app.core.permissions import SystemRole


def test_register_citizen_success(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "phone": "9998887771",
            "email": "tester@patna.gov",
            "password": "SecurePassword123!",
            "full_name": "Ramesh Kumar",
            "preferred_language": "hi",
            "district": "Patna",
            "block": "Patna Sadar",
            "consent_given": True
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert data["full_name"] == "Ramesh Kumar"
    assert SystemRole.REGISTERED_CITIZEN in data["roles"]


def test_register_citizen_requires_consent(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "phone": "9998887772",
            "password": "SecurePassword123!",
            "full_name": "No Consent User",
            "consent_given": False
        }
    )
    assert response.status_code == 400
    assert "accept the Terms of Service" in response.json()["detail"]


def test_login_success(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "phone_or_email": "9876500001",
            "password": "CitizenPass2026!"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_password(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "phone_or_email": "9876500001",
            "password": "WrongPassword!"
        }
    )
    assert response.status_code == 401


def test_rbac_citizen_forbidden_admin_endpoint(client, citizen_token):
    token, _ = citizen_token
    response = client.get(
        "/api/v1/admin/users",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 403


def test_rbac_admin_allowed_admin_endpoint(client, admin_token):
    token, _ = admin_token
    response = client.get(
        "/api/v1/admin/users",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
