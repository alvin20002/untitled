# ADR 001: Use a Modular Monolith

- Status: Accepted

## Context

The assignment allows either a modular monolith or microservices. The team needs a system that is quick to implement, easy to explain in a defense, and still demonstrates architectural boundaries.

## Decision

Implement FlowForge as a modular monolith with explicit router, service, repository, and model layers.

## Consequences

- Positive:
  - simpler local development and deployment
  - easier end-to-end debugging during demo
  - still supports clear module boundaries and contracts
- Negative:
  - independent scaling of individual modules is limited
  - future service extraction would require additional work

