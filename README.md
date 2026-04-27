# FlowForge

FlowForge is a multi-tier team workflow platform built for the "Design of Multi-Tier Internet Applications" project assignment. It includes a browser-based frontend, a layered REST backend, and a database-backed data tier. Users can register, create projects, manage tasks, comment on work items, and review status from a dashboard. Admins can manage roles and inspect the audit log.

## Theme and Requirement Fit

- Theme selected: Team Task/Workflow System
- Roles: `member`, `admin`
- Core entities: `User`, `Project`, `Task`, `Comment`, `AuditEvent`
- CRUD entities: `Project`, `Task`
- Read-heavy cached endpoint: `GET /api/v1/dashboard/summary`
- Versioned API: `/api/v1`
- Health endpoints: `GET /health`, `GET /ready`
- Deployment assets: Docker, Compose, GitHub Actions CI

## Stack

- Frontend: static SPA with vanilla JavaScript, HTML, CSS, served by Nginx
- Backend: Python, FastAPI, SQLAlchemy
- Database: PostgreSQL in Docker Compose, SQLite for local tests/demo fallback
- Auth: JWT bearer tokens with role claims
- Observability: structured JSON request logs

## Features

- Sign up and sign in flows
- Project creation, update, deletion
- Task creation, update, deletion
- Task comments
- Dashboard with cached metrics
- Admin-only user role changes
- Admin-only audit log inspection
- Graceful error handling for validation, auth, and dependency failures

## Repository Layout

- `frontend/`: browser UI and Nginx config
- `backend/app/`: FastAPI application with controller/service/repository layers
- `backend/tests/`: backend tests
- `docs/`: architecture, ADRs, evaluation, technical debt, API contracts
- `.github/workflows/`: CI pipeline

## Environment Variables

See [.env.example](/C:/Users/hp/Documents/Codex/2026-04-27/files-mentioned-by-the-user-project/.env.example).

Required values:

- `SECRET_KEY`: signing key for JWT tokens
- `DATABASE_URL`: SQLAlchemy connection string

Useful toggles:

- `AUTO_INIT_DB`: create schema at startup
- `AUTO_SEED_DEMO`: create demo users/data at startup
- `CACHE_TTL_SECONDS`: dashboard cache duration

## Run Locally

### Backend

1. Create a Python environment.
2. Install requirements:

```bash
pip install -r backend/requirements.txt
```

3. Start the API from the repository root:

```bash
set PYTHONPATH=backend
uvicorn app.main:app --reload
```

The backend defaults to `sqlite:///./flowforge.db` if `DATABASE_URL` is not set.

### Frontend

The frontend is static. You can serve `frontend/` with any simple HTTP server, or use Docker Compose below.

For a no-Docker local boot:

```bash
python -m http.server 8080 --directory frontend
```

When opened from `http://localhost:8080`, the SPA calls the backend at `http://localhost:8000`.

## Run with Docker Compose

From the repository root:

```bash
docker compose up --build
```

URLs:

- Frontend: `http://localhost:8080`
- Backend docs: `http://localhost:8000/docs`
- Health: `http://localhost:8000/health`
- Readiness: `http://localhost:8000/ready`

## Demo Credentials

- Admin: `admin@flowforge.local` / `Admin123!`
- Member: `member@flowforge.local` / `Member123!`

## Testing

Run backend tests:

```bash
set PYTHONPATH=backend
pytest backend/tests
```

CI also validates frontend JavaScript syntax and builds both Docker images.

## Demo Steps

### Happy Path

1. Sign in as the admin demo user.
2. Create a project.
3. Create a task in that project and assign it.
4. Add a comment to the task.
5. Open the admin panel and show the audit log.
6. Sign out and sign in as a member to show role-based restrictions.

### Failure Path

1. Start the stack with Docker Compose.
2. Stop the database container: `docker compose stop db`
3. Refresh the UI or call `GET /ready`.
4. Show the backend returning a graceful `503` response.
5. Restart the database container: `docker compose start db`
6. Refresh again and show the recovery.

## API Contract Notes

Key endpoints are documented in [docs/api_contracts.md](/C:/Users/hp/Documents/Codex/2026-04-27/files-mentioned-by-the-user-project/docs/api_contracts.md). Interactive OpenAPI docs are also available at `/docs`.

## Security Notes

- Passwords are hashed with PBKDF2-HMAC-SHA256.
- JWT tokens carry subject and role claims.
- Protected endpoints return `401` for missing/invalid tokens and `403` for insufficient roles.
- Structured validation errors are returned as a consistent JSON envelope.
- Secrets are environment-driven and not committed as real values.

## Libraries Used

- FastAPI
- SQLAlchemy
- psycopg
- PyJWT
- pytest
- httpx
- Nginx
- PostgreSQL

## Documentation

- [Architecture](/C:/Users/hp/Documents/Codex/2026-04-27/files-mentioned-by-the-user-project/docs/architecture.md)
- [API Contracts](/C:/Users/hp/Documents/Codex/2026-04-27/files-mentioned-by-the-user-project/docs/api_contracts.md)
- [Architecture Evaluation](/C:/Users/hp/Documents/Codex/2026-04-27/files-mentioned-by-the-user-project/docs/architecture_evaluation.md)
- [Technical Debt](/C:/Users/hp/Documents/Codex/2026-04-27/files-mentioned-by-the-user-project/docs/technical_debt.md)
- [ADR 001](/C:/Users/hp/Documents/Codex/2026-04-27/files-mentioned-by-the-user-project/docs/adr/001-modular-monolith.md)
- [ADR 002](/C:/Users/hp/Documents/Codex/2026-04-27/files-mentioned-by-the-user-project/docs/adr/002-auth-and-data-platform.md)
