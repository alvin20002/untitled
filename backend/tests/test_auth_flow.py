from __future__ import annotations


def test_register_login_and_me(client) -> None:
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Casey Nguyen",
            "email": "casey@example.com",
            "password": "StrongPass1!",
        },
    )
    assert register_response.status_code == 201
    token = register_response.json()["access_token"]

    me_response = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "casey@example.com"

    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "casey@example.com", "password": "wrongpass"},
    )
    assert bad_login.status_code == 401
    assert bad_login.json()["error"]["code"] == "invalid_credentials"


def test_protected_endpoint_requires_authentication(client) -> None:
    response = client.get("/api/v1/projects")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "authentication_required"

