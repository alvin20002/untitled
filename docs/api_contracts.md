# API Contracts

All business endpoints are versioned under `/api/v1`.

## Authentication

### `POST /api/v1/auth/register`

- Purpose: create a member account
- Request body:

```json
{
  "full_name": "Priya Anand",
  "email": "priya@example.com",
  "password": "StrongPass1!"
}
```

- Success: `201`
- Errors: `409`, `422`

### `POST /api/v1/auth/login`

- Purpose: exchange credentials for a bearer token
- Success: `200`
- Errors: `401`, `422`

### `GET /api/v1/auth/me`

- Purpose: return the authenticated user profile
- Success: `200`
- Errors: `401`

## Projects

### `GET /api/v1/projects`

- Purpose: list projects with owner and task counts
- Success: `200`
- Errors: `401`, `503`

### `POST /api/v1/projects`

- Purpose: create a project owned by the authenticated user
- Success: `201`
- Errors: `401`, `422`, `503`

### `PUT /api/v1/projects/{project_id}`

- Purpose: update an owned or admin-managed project
- Success: `200`
- Errors: `401`, `403`, `404`, `422`

### `DELETE /api/v1/projects/{project_id}`

- Purpose: delete an owned or admin-managed project
- Success: `200`
- Errors: `401`, `403`, `404`

## Tasks

### `GET /api/v1/tasks?project_id={id}`

- Purpose: list tasks for a selected project
- Success: `200`
- Errors: `401`, `503`

### `POST /api/v1/tasks`

- Purpose: create a task
- Success: `201`
- Errors: `401`, `404`, `422`

### `PUT /api/v1/tasks/{task_id}`

- Purpose: update a task if the user is admin, creator, assignee, or project owner
- Success: `200`
- Errors: `401`, `403`, `404`, `422`

### `DELETE /api/v1/tasks/{task_id}`

- Purpose: delete an authorized task
- Success: `200`
- Errors: `401`, `403`, `404`

## Comments

### `POST /api/v1/tasks/{task_id}/comments`

- Purpose: add a comment to a task
- Success: `201`
- Errors: `401`, `404`, `422`

### `DELETE /api/v1/comments/{comment_id}`

- Purpose: remove a comment if admin or author
- Success: `200`
- Errors: `401`, `403`, `404`

## Dashboard

### `GET /api/v1/dashboard/summary`

- Purpose: return aggregate dashboard metrics and recent activity
- Success: `200`
- Errors: `401`, `503`

## Users

### `GET /api/v1/users`

- Purpose: return the user directory for task assignment
- Success: `200`
- Errors: `401`

## Admin

### `GET /api/v1/admin/users`

- Purpose: list users for role management
- Success: `200`
- Errors: `401`, `403`

### `PATCH /api/v1/admin/users/{user_id}/role`

- Purpose: change a user's role
- Success: `200`
- Errors: `401`, `403`, `404`, `422`

### `GET /api/v1/admin/audit-events`

- Purpose: inspect recent audit entries
- Success: `200`
- Errors: `401`, `403`

## Health

### `GET /health`

- Purpose: liveness probe
- Success: `200`

### `GET /ready`

- Purpose: dependency readiness probe
- Success: `200`
- Errors: `503`

## Error Envelope

All expected failures use a consistent shape:

```json
{
  "error": {
    "code": "validation_error",
    "message": "The request payload is invalid.",
    "details": {}
  }
}
```

