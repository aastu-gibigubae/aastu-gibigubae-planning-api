# Coding Standards

**Status:** `CONFIRMED`.

## 1. General

- Follow the agreed architecture: modular monolith, layered backend.
- Keep business logic in services, independent of HTTP.
- Keep SQLAlchemy models separate from Pydantic API schemas.
- Centralize authorization and business-rule enforcement.
- Avoid unnecessary abstractions and premature complexity.
- Do not change architecture without a concrete reason and a decision record.

## 2. Python and tooling

- Python 3.13+.
- Ruff line length: 100; lint rules: `E`, `F`, `I`, `B`, `UP`.
- Type hints and modern Python syntax (`from __future__ import annotations` where useful).
- Use Pydantic v2 and Pydantic Settings.
- Use SQLAlchemy 2.x style and Alembic migrations for every schema change.
- No raw secrets in code; read configuration from settings/environment.

## 3. Layering

- API routes: parsing, authorization dependencies, response mapping; no core business rules.
- Services: business rules, state transitions, authorization decisions, transactions, audit/revision writes.
- Models: persistence and constraints only.
- Transactions: business change + audit log (+ revision/history) fail or succeed together.

## 4. Domain invariants to respect

- Never hard-delete business records; soft delete with reason and actor.
- Never let clients set approval status arbitrarily; use dedicated workflow services.
- Never let users modify their own permissions or grant/revoke above their authority.
- Never derive `is_admin` from SSO `role`; use SSO `admin`. SSO `role` is not stored. Only SSO-derived administrators can grant/revoke `GLOBAL_ALL`; `GLOBAL_ALL` holders cannot.
- Keep Overall Administrator, `GLOBAL_ALL`, and `UNIT_ALL` distinct; `GLOBAL_ALL` and `UNIT_ALL` are local permission bundles, not administrator roles.
- Do not add separate permission-management or administrator-assignment tables/entities; store local permissions in `user_permissions`.
- Preserve carry-over lineage and approval history append-only.
- Validate plan/report type-specific fields.

## 5. API and contract

- Contract-first: update `openapi.yaml` before implementation per [`../WORKING_AGREEMENT.md`](../WORKING_AGREEMENT.md).
- Base path `/api/v1`, JSON, camelCase, errors `{code, message}`.
- Backend enforces all security rules.

## 6. Git workflow

- Branch from `main` as `feature/<name>`.
- Open a pull request and get one review.
- Keep migrations and code changes together in the PR.
- Do not commit `.env` or generated caches.

## 7. Documentation

- Update the owning doc when rules change.
- Mark decisions using status labels in [`../README.md`](../README.md).
- Record major technical decisions as ADRs in [`../decisions/`](../decisions/README.md).
