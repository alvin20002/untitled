from __future__ import annotations

from app.db.session import SessionLocal
from backend.tests.helpers import create_user


def _login_headers(client, email: str, password: str) -> dict[str, str]:
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_member_cannot_access_admin_endpoints(client) -> None:
    with SessionLocal() as db:
        create_user(
            db,
            full_name="Regular Member",
            email="member@example.com",
            password="Member123!",
            role="member",
        )

    headers = _login_headers(client, "member@example.com", "Member123!")
    response = client.get("/api/v1/admin/users", headers=headers)
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "forbidden"
