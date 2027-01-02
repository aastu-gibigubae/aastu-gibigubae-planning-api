# Backend Architecture

**Status:** `CONFIRMED` layering; current repository implementation is early (`IMPLEMENTED` only for health/db infrastructure and service stubs).

## 1. Technology

- Python 3.13+
- FastAPI, Pydantic v2, Pydantic Settings
- PostgreSQL 18 via SQLAlchemy 2.x and psycopg 3
- Alembic migrations
- uv dependency management
- pytest, Ruff
- Docker Compose for local PostgreSQL

## 2. Repository layers

```text
src/app/
  api/
    routes/       HTTP endpoints; request parsing and response mapping only
    router.py     API router assembly
  core/
    config.py     Pydantic Settings loaded from environment
  db/
    base.py       SQLAlchemy declarative base / metadata
    session.py    Engine and session management
  models/         SQLAlchemy ORM models (database)
  schemas/        Pydantic request/response schemas (separate from models)
  services/       Business logic, SSO integration, authorization, workflows
migrations/       Alembic environment and revisions
tests/            pytest suite
openapi.yaml      HTTP contract shared with frontend
```

## 3. Layering rules

1. **API layer**
   - Depends on schemas and services.
   - Must not contain core business rules or construct raw SQL.
   - Maps service outcomes to HTTP responses and error codes.
2. **Service layer**
   - Implements business rules, state transitions, authorization decisions, and transaction coordination.
   - Must be usable independently of HTTP.
   - Raises domain/application errors that routes translate.
3. **Database layer**
   - SQLAlchemy models define persistence and constraints.
   - Alembic migrations are the only way schema changes reach the database.
   - API schemas must not be reused as ORM models.

## 4. Cross-cutting concerns

### Authorization

All protected endpoints use centralized dependencies/services that verify:

1. Authenticated application session.
2. SSO-derived Overall Administrator status.
3. `GLOBAL_ALL` permission bundle (respecting its restriction against managing `GLOBAL_ALL`).
4. Unit-scoped permission or bundle for the target unit.
5. Operation-specific business rules, including grant/revoke authority and self-modification restrictions.

No endpoint may invent its own ad-hoc permission check. See [`authentication-and-authorization.md`](authentication-and-authorization.md).

### Transactions and audit

- Important operations write the business change and audit event in the same transaction.
- If the business operation fails, audit events must roll back with it.
- Approval and permission changes also write audit records transactionally.
- Meaningful edits write record revisions in the same transaction.

### Errors

Define reusable application errors (auth, forbidden, not found, conflict, validation) and translate them consistently at the API layer. See [`../domain/planning-rules.md`](../domain/planning-rules.md) and [`../api/conventions.md`](../api/conventions.md) for response codes.

## 5. Current state and stubs

- `src/app/services/sso.py` isolates SSO calls; request/response field names still require confirmation.
- `src/app/services/progress.py` implements the proposed SRS 4.11 weekly progress method.
- `src/app/services/permissions.py` implements permission resolution and local grant/revoke rules.
- Database engine/session and Alembic are wired; the permission foundation models (`users`, `organizational_units`, `user_permissions`, `activity_logs`) and their migration are implemented. Remaining domain models are implemented per the roadmap.
- Authentication/session dependencies and HTTP routes beyond health are not implemented yet.

## 6. Testing and quality gates

- Run `uv run ruff check .` and `uv run pytest`.
- Database tests require PostgreSQL 18 (Docker locally, service container in CI).
- New constraints and state transitions require tests.
- Follow [`../development/testing-strategy.md`](../development/testing-strategy.md).
