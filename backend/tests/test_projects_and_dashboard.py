from __future__ import annotations

from app.db.session import SessionLocal
from app.models.user import User
from backend.tests.helpers import create_user


def _login_headers(client, email: str, password: str) -> dict[str, str]:
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_project_task_comment_and_dashboard_flow(client) -> None:
    with SessionLocal() as db:
        create_user(
            db,
            full_name="Amina Kovac",
            email="admin@example.com",
            password="Admin123!",
            role="admin",
        )
        create_user(
            db,
            full_name="Leo Martins",
            email="member@example.com",
            password="Member123!",
        )

    headers = _login_headers(client, "admin@example.com", "Admin123!")

    users_response = client.get("/api/v1/users", headers=headers)
    assert users_response.status_code == 200
    assignee_id = next(user["id"] for user in users_response.json() if user["email"] == "member@example.com")

    project_response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "Architecture Sprint",
            "description": "Track the first sprint for the architecture documentation and MVP delivery.",
        },
    )
    assert project_response.status_code == 201
    project_id = project_response.json()["id"]

    task_response = client.post(
        "/api/v1/tasks",
        headers=headers,
        json={
            "title": "Document API contracts",
            "description": "Write the versioned API contract notes for the first release.",
            "project_id": project_id,
            "assignee_id": assignee_id,
            "priority": "high",
        },
    )
    assert task_response.status_code == 201
    task_id = task_response.json()["id"]

    comment_response = client.post(
        f"/api/v1/tasks/{task_id}/comments",
        headers=headers,
        json={"body": "Please include failure responses and auth headers."},
    )
    assert comment_response.status_code == 201

    dashboard_response = client.get("/api/v1/dashboard/summary", headers=headers)
    assert dashboard_response.status_code == 200
    payload = dashboard_response.json()
    assert payload["project_total"] == 1
    assert payload["task_total"] == 1
    assert payload["tasks_by_status"]["todo"] == 1
    assert payload["recent_activity"]

