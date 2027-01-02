# Testing Strategy

**Status:** `CONFIRMED`; specific coverage thresholds are not defined (`OPEN`).

## 1. Tools

- pytest for backend tests.
- PostgreSQL 18 for database-backed tests (Docker locally, service container in CI).
- Ruff for linting.
- No SQLite substitution for PostgreSQL constraint tests.

## 2. Test categories

### Database/infrastructure

- Database reachability and session/transaction behavior.
- Alembic wiring and migrations apply cleanly.
- Constraint tests: unique constraints, permission scope rules (including NULL handling for `GLOBAL_ALL`), weekly overlap exclusion constraint, period-number and budget checks, percentage range.

### Authentication and sessions

- SSO sign-in success/failure mapping (mock external SSO in tests).
- Local user creation/update and stable SSO identity mapping.
- Session creation stores only hash, expiry/revocation validation, logout.
- SSO `admin` mapping: any non-null `admin` value grants Overall Administrator authority; null or missing does not.
- Sync revokes Overall Administrator authority when SSO changes, preserves other permissions, and does not revoke on SSO outage.

### Authorization

- Effective permission calculation for Overall Administrator (SSO), `GLOBAL_ALL`, `UNIT_ALL`, individual unit permissions; keep the three concepts distinct.
- Grant and revoke hierarchy: who can grant/revoke what; no self-modification for any user including administrators and bundle holders; no granting/revoking above authority.
- Only an SSO-derived Overall Administrator can grant or revoke `GLOBAL_ALL`; `GLOBAL_ALL` holders can grant/revoke `UNIT_ALL` and individual unit permissions including `ASSIGN_PERMISSIONS`, but cannot grant or revoke `GLOBAL_ALL`.
- `UNIT_ALL` includes `READ`, `WRITE`, `APPROVE_PLANS`, `APPROVE_REPORTS`, and `ASSIGN_PERMISSIONS` within its unit, can manage individual unit permissions there, and cannot grant/revoke `UNIT_ALL` or `GLOBAL_ALL` or act outside the unit.
- No local permission operation can change SSO-derived Overall Administrator status.
- `GLOBAL_ALL` holders can read/create/update eligible records and approve/return plans and reports across all units, subject to business rules.
- Backend rejects unauthorized operations regardless of frontend behavior.

### Domain workflows

- Weekly overlap/duplicate conflict returns updated/409 behavior as per contract.
- Carry-over creates predecessor link and preserves lineage; deletion keeps history.
- Plan type validation and annual committee/budget rules.
- Approval transitions: only valid transitions allowed; return requires reason; resubmission preserves history; self-approval policy remains configurable/prohibited by default pending API-01 confirmation.
- Editing restrictions for approved/expired records; administrator correction requires reason and creates revision.
- Soft deletion requires reason and records deletion; no hard delete paths.
- Audit events and revisions commit atomically with business changes; failures roll back both.

### Services and API

- Service unit tests for progress/calculation logic.
- API tests for contract behavior, status codes, error shape, and auth requirements.

## 3. Practice

- Each roadmap phase is tested before moving to the next.
- Prefer testing behavior and invariants over implementation details.
- External SSO calls are mocked or isolated in tests.
- Run before PR:

```bash
uv run ruff check .
uv run pytest
```
