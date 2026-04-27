# ADR 002: Use JWT Auth with PostgreSQL as the Primary Deployment Database

- Status: Accepted

## Context

The project requires authentication, authorization, and a defendable data tier. The team also needs a local environment that can be started predictably in Docker Compose.

## Decision

- Use JWT bearer tokens for API authentication
- Use PostgreSQL as the primary database in Compose
- Keep SQLite available for lightweight local tests and fallback development

## Consequences

- Positive:
  - clear separation between authentication and authorization
  - PostgreSQL matches the recommended course direction
  - SQLite keeps tests fast and easy to run
- Negative:
  - there is some operational complexity from supporting two database modes
  - JWT revocation is limited without additional token management features

