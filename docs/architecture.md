# Architecture

## System Overview

FlowForge is implemented as a modular monolith with a clear multi-tier structure:

- Presentation tier: static SPA served by Nginx
- Application tier: FastAPI REST API
- Data tier: PostgreSQL in Compose, SQLite fallback for local dev/tests

## Container Diagram

```mermaid
graph LR
    User["Student / Admin User"] --> Frontend["Frontend SPA (Nginx)"]
    Frontend --> Backend["FlowForge API (FastAPI)"]
    Backend --> DB["PostgreSQL"]
```

## Backend Module Diagram

```mermaid
graph TD
    Router["API Routers"] --> Services["Service Layer"]
    Services --> Repos["Repository Layer"]
    Repos --> Models["SQLAlchemy Models"]
    Models --> DB["Database"]
    Services --> Cache["Dashboard TTL Cache"]
    Services --> Audit["Audit Event Writer"]
```

## Layering

- Routers handle HTTP concerns and request/response models.
- Services enforce business rules, authorization decisions, transaction boundaries, and cache invalidation.
- Repositories isolate query logic and eager loading choices.
- Models define persistence structure and relationships.

## Versioning

The backend exposes its contract under `/api/v1`. A future incompatible release can be introduced under `/api/v2` without breaking existing clients.

## Security Model

- Authentication: JWT bearer token signed with `SECRET_KEY`
- Authorization: role checks plus ownership checks
- `member`: can use normal workflow features
- `admin`: can manage roles and inspect the audit log

Failure behaviors:

- Missing or invalid token: `401`
- Authenticated but not allowed: `403`

## Data Design

Core entities:

- `User`
- `Project`
- `Task`
- `Comment`
- `AuditEvent`

Relationships:

- one user owns many projects
- one project has many tasks
- one task has many comments
- one user can create and be assigned many tasks

## Performance and Scalability

The read-heavy dashboard endpoint uses a short in-memory TTL cache:

- Endpoint: `GET /api/v1/dashboard/summary`
- Cache invalidation: on project, task, and comment writes
- Rationale: reduces repeated aggregate queries during dashboard refreshes

## Data Tier Concerns

- Repository queries use eager loading (`selectinload`) to avoid common N+1 issues when loading owners, assignees, and comments.
- Write flows record audit events in the same unit of work as their business change to keep history coherent.
- Readiness uses a real database check instead of a static flag.

## Observability

- Request logs are structured JSON.
- Each request gets an `x-request-id`.
- `/health` checks liveness.
- `/ready` checks database dependency readiness.

