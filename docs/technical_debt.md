# Technical Debt

## 1. Replace startup schema creation with formal migrations

- Current state: `AUTO_INIT_DB` uses SQLAlchemy metadata creation
- Debt: convenient for demos, weaker for production change management
- Paydown plan: introduce Alembic migrations and run them in CI/Compose startup

## 2. Move in-memory cache to shared infrastructure

- Current state: dashboard cache is process-local
- Debt: does not coordinate across multiple backend instances
- Paydown plan: replace TTL cache with Redis and event-driven invalidation

## 3. Expand frontend test coverage

- Current state: CI performs JavaScript syntax checks and backend tests only
- Debt: UI regressions could slip through
- Paydown plan: add Playwright happy-path and failure-path smoke tests

## 4. Harden token lifecycle management

- Current state: access tokens are long-lived and there is no refresh-token flow
- Debt: limited session management flexibility
- Paydown plan: add refresh tokens, revocation strategy, and shorter access token TTLs

