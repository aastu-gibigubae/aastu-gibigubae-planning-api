# AGENTS.md

This file is the instruction manual for AI coding agents working in this repository. Keep it concise; detailed rules live in `docs/`.

## Project

AASTU Gibi Gubae Planning and Reporting API — backend for managing plans, weekly progress, periodic reports, approvals, permissions, and audit history for 10 departments plus the Gibi Gubae Secretariat office.

Tech stack: Python 3.13, FastAPI, Pydantic v2, PostgreSQL 18, SQLAlchemy 2, Alembic, uv, pytest, Ruff, Docker Compose for local DB. Modular monolith. Frontend is a separate React + TypeScript repo.

## Read before changing code

1. `docs/requirements/overview.md`
2. `docs/architecture/backend-architecture.md`
3. The owning document for your task (see `docs/README.md` reading map):
   - Auth/permissions: `docs/architecture/authentication-and-authorization.md`
   - Planning/reporting/approval rules: `docs/domain/`
   - Database: `docs/database/`
   - API: `docs/api/` and `openapi.yaml`
   - Setup/testing: `docs/development/`

Do not load every document blindly; read the ones relevant to the task.

## Non-negotiable rules

- `openapi.yaml` is the API contract source of truth. Change it first per `docs/WORKING_AGREEMENT.md`.
- Backend enforces all authentication and authorization; frontend checks are UX only.
- Overall Administrator authority comes only from SSO `admin` (`sub_admin`, `admin`, `super_admin` all map to the same Overall Administrator). Never derive it from `role`. Never create local Overall Administrators.
- Keep the three concepts distinct: Overall Administrator (SSO-derived, not locally grantable), `GLOBAL_ALL` (ordinary local permission bundle; cannot grant/revoke `GLOBAL_ALL`), and `UNIT_ALL` (local bundle for one unit including `READ`, `WRITE`, `APPROVE_PLANS`, `APPROVE_REPORTS`, `ASSIGN_PERMISSIONS`).
- Do not add separate permission-management or administrator-assignment tables/entities. Do not reintroduce JWT, MySQL, SQLite, or permission DENY rules.
- Only an SSO-derived Overall Administrator can grant or revoke `GLOBAL_ALL`. No user may modify their own permissions. `GLOBAL_ALL` holders can grant/revoke `UNIT_ALL` and individual unit permissions including `ASSIGN_PERMISSIONS`, but cannot grant/revoke `GLOBAL_ALL`. `UNIT_ALL` holders cannot grant/revoke `UNIT_ALL` or `GLOBAL_ALL`. No local permission operation can change Overall Administrator status.
- Never hard-delete business records; soft delete with reason, actor, and timestamp.
- Never let ordinary update endpoints set approval status. Use dedicated workflow services.
- Audit logs, approval history, and record revisions are written in the same transaction as the business operation.
- Business records in ended periods or approved status are not editable by ordinary users; administrators may correct with a reason and revision.
- Store only necessary SSO fields; never log credentials or tokens; store only session token hashes.
- Dates are Gregorian in the backend; Ethiopian calendar conversion is frontend-only.
- Do not invent missing business rules. `OPEN` items in docs must remain unresolved or configurable until confirmed: report templates/calculations, `ASSIGN_PERMISSIONS` grant scope, SSO directory pagination, period boundaries, session transport confirmation.
- Do not change architecture or add frameworks/microservices/Redis/Kafka/Kubernetes without a concrete reason and ADR.

## Repository layout

```text
src/app/
  api/        FastAPI routes
  core/       settings/config
  db/         engine, session, base
  models/     SQLAlchemy models
  schemas/    Pydantic request/response schemas
  services/   business logic, SSO, progress, authorization
migrations/   Alembic revisions
tests/        pytest tests
docs/         modular documentation (start at docs/README.md)
openapi.yaml  HTTP contract
```

## Commands

```bash
docker compose up -d db
uv sync --dev
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
uv run ruff check .
uv run pytest
```

## Workflow

- Branch from `main` as `feature/<name>`; open a PR; get one review.
- Run lint and tests before claiming completion. Tests require PostgreSQL 18.
- Update the owning documentation when a rule or decision changes.
- Record significant technical decisions as ADRs in `docs/decisions/`.
- Do not commit `.env` or secrets.
- Preserve unrelated user changes in the working tree.
