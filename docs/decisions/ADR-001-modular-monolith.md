# ADR-001: Modular Monolith Architecture

## Status

Accepted

## Date

2026-12-28

## Context

The AASTU Gibi Gubae Planning and Reporting System has several related domains: authentication, permissions, organizational units, planning, reporting, approvals, and audit/history. The system serves 11 organizational units and is developed by a small team for shared hosting. The requirements emphasize centralized business rules, transactional consistency between business changes and audit records, and avoiding unnecessary complexity.

## Decision

Build the backend as a **modular monolith** using FastAPI, PostgreSQL, SQLAlchemy, and Alembic. Organize code by responsibility (auth/users, permissions, units, planning, reporting, approvals, audit/history) with clear service boundaries, while deploying as one application.

## Alternatives considered

### Microservices
- Pros: independent deployment per service.
- Cons: distributed transactions for audit/approval invariants, operational overhead, unsuitable for small team/shared hosting requirements.
- Rejected: no demonstrated requirement; conflicts with requirements.

### Single unstructured application
- Pros: quickest to start.
- Cons: business rules, authorization, and persistence tangled together; harder to test and maintain.
- Rejected: modular boundaries are needed for correctness and maintainability.

## Consequences

- One deployment and one database keep transactions simple: business changes, audit logs, approvals, and revisions commit together.
- Module boundaries must be enforced by code organization and service interfaces.
- Do not introduce microservices, Redis, Kafka, or Kubernetes without a demonstrated requirement.
- Business logic stays independent of HTTP endpoints.
