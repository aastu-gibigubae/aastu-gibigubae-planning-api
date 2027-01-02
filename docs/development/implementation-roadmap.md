# Implementation Roadmap

**Status:** `CONFIRMED` order. Each phase must be tested before proceeding to the next.

## Phase 1: Database Foundation

Implement:

- `users`
- `organizational_units`
- `user_permissions`

Also establish:

- SQLAlchemy Base.
- Database engine and session management.
- Alembic integration.
- Initial database migration.
- Database constraints and tests.

Reference: [`../database/database-design.md`](../database/database-design.md), [`../database/data-integrity.md`](../database/data-integrity.md).

## Phase 2: Authentication

Implement:

- SSO sign-in integration.
- SSO user synchronization.
- Local user creation and updating.
- Application session creation.
- Session validation.
- Session revocation and logout.
- Periodic SSO synchronization.

Reference: [`../architecture/authentication-and-authorization.md`](../architecture/authentication-and-authorization.md), ADR-002.

## Phase 3: Authorization

Implement:

- SSO-derived Overall Administrator authority (distinct from local permissions).
- `GLOBAL_ALL` permission bundle (cannot grant/revoke `GLOBAL_ALL`).
- `UNIT_ALL` permission bundle (includes `READ`, `WRITE`, `APPROVE_PLANS`, `APPROVE_REPORTS`, `ASSIGN_PERMISSIONS`; cannot grant/revoke `UNIT_ALL` or `GLOBAL_ALL`).
- Individual unit permissions.
- Permission grant/revoke services with backend authority checks and no self-modification.
- Centralized permission checking.
- Backend authorization enforcement.

Reference: [`../architecture/authentication-and-authorization.md`](../architecture/authentication-and-authorization.md), ADR-003.

## Phase 4: Planning

Implement:

- Weekly plans.
- Weekly activities.
- Carry-over activities.
- Quarterly plans.
- Half-year plans.
- Annual plans.
- Annual budgets.
- Executive committee relationships.

Reference: [`../domain/planning-rules.md`](../domain/planning-rules.md).

## Phase 5: Reporting and Approvals

Implement:

- Quarterly reports.
- Half-year reports.
- Annual reports.
- Report items.
- Approval workflows.
- Return-for-correction workflow.
- Approval history.

Reference: [`../domain/reporting-rules.md`](../domain/reporting-rules.md), [`../domain/approval-workflow.md`](../domain/approval-workflow.md).

Note: report schema details are `OPEN` pending actual institutional templates; keep affected parts provisional.

## Phase 6: Historical Records and Accountability

Implement:

- Activity logs.
- Soft deletion.
- Deletion records.
- Record revisions.
- Administrator revision-history access.
- Edited indicators.

Reference: [`../database/data-integrity.md`](../database/data-integrity.md).

## Open items to resolve before finalizing affected work

- SSO directory pagination/completeness.
- `ASSIGN_PERMISSIONS` grant scope.
- Report templates and report calculations.
- Frontend session transport confirmation.
- Period boundary conventions.
- Hosting support verification.
