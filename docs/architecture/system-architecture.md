# System Architecture

**Status:** `CONFIRMED` architecture direction; implementation details marked `PROPOSED` where not yet built.

## 1. Overview

The backend is a **modular monolith** built with FastAPI, PostgreSQL, SQLAlchemy, and Alembic. A separate React + TypeScript frontend consumes the API contract in `openapi.yaml`.

```text
React + TypeScript frontend (separate repo)
        |
        | HTTPS, JSON, application session
        v
FastAPI backend (modular monolith)
  - HTTP API layer
  - Application services
  - SQLAlchemy models
  - Central authorization
        |
        | SQL / transactions
        v
PostgreSQL 18

External dependency:
  AASTU Gibi Gubae SSO service
```

## 2. Modules

The backend is organized by responsibility, not as microservices:

| Module area | Responsibility |
|---|---|
| Auth | SSO sign-in, application session creation/validation/revocation, logout |
| Users and sync | Local user records, SSO user mapping, sign-in and periodic synchronization |
| Organizational units | The 11 units and mapping/listing |
| Permissions | Grant/revoke local permissions and bundles (`UNIT_ALL`, `GLOBAL_ALL` with its restriction); effective-permission calculation |
| Planning | Weekly, quarterly, half-year, annual plans; activities; carry-over; budgets; committees |
| Reporting | Quarterly, half-year, annual reports and report items |
| Approvals | Submission, approval, return-for-revision, approval history |
| Audit and history | Activity logs, soft deletion records, record revisions |

Keep business logic out of HTTP route handlers where practical. Services coordinate multiple models, enforce business rules, and write audit/revision records in the same transaction.

## 3. External boundaries

### SSO service

- Base URL from `SSO_BASE_URL` (`https://aastugibigubae-sso.onrender.com` by default).
- Relevant endpoints: `POST /api/v1/auth/sign-in` and `GET /api/v1/users`.
- All SSO calls are isolated in `src/app/services/sso.py`.
- SSO passwords must never be logged or stored.
- SSO tokens are not application session tokens.

### Frontend

- Owns Amharic UI and Ethiopian calendar conversion.
- Sends Gregorian dates to the backend.
- Treats backend authorization and status rules as authoritative.
- Owns PDF export.

## 4. Hosting and runtime

- Development: application runs on the development machine, PostgreSQL in Docker Compose (`postgres:18`).
- Production: intended shared hosting; Docker packaging not currently required.
- Hosting must support Python/FastAPI and PostgreSQL; verification is `OPEN`.

## 5. Constraints

- Do not introduce microservices, Redis, Kafka, or Kubernetes without a demonstrated requirement.
- Do not duplicate business rules in the frontend.
- Do not add unnecessary abstractions or premature complexity.
- Do not change the agreed architecture without a concrete reason and a decision record.

See [`backend-architecture.md`](backend-architecture.md), [`authentication-and-authorization.md`](authentication-and-authorization.md), and [`../decisions/ADR-001-modular-monolith.md`](../decisions/ADR-001-modular-monolith.md).
