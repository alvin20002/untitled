# Architecture Evaluation

## Scenario 1: Database becomes unavailable during a demo

- Risk: user requests fail with generic errors and the team cannot explain recovery behavior
- Mitigation:
  - `/ready` performs a live database probe
  - database failures are mapped to `503`
  - frontend shows a human-readable failure message instead of a blank screen
  - recovery is demonstrable by restarting the database and retrying

## Scenario 2: Unauthorized user attempts admin actions

- Risk: role separation is unclear or bypassable
- Mitigation:
  - JWT authentication is enforced on protected endpoints
  - admin endpoints require explicit role checks
  - `401` and `403` are intentionally separated
  - the frontend hides admin-only UI for non-admin users while the backend remains authoritative

## Scenario 3: Dashboard is refreshed frequently by multiple users

- Risk: repeated aggregate queries create unnecessary load
- Mitigation:
  - dashboard summary is cached in memory for a short TTL
  - cache is invalidated on project, task, and comment writes
  - repository queries use eager loading to reduce N+1 issues on entity lists

## Residual Risks

- The cache is per application instance; a scaled deployment would need shared cache invalidation.
- Automatic schema creation is acceptable for a course demo but should evolve into formal migrations.
- The SPA currently depends on the backend remaining reachable at the same origin path.

