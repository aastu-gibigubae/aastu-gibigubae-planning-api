# Requirements Overview

**Status:** `CONFIRMED`
**Source:** *Software Requirements Specification: Planning and Reporting System*, Version 0.1, December 12, 2026, plus confirmed management clarifications summarized in the working specification.

## 1. Purpose

The AASTU Gibi Gubae Planning and Reporting System manages organizational planning, weekly progress, periodic reporting, approvals, and administrative responsibilities for the Gibi Gubae.

The backend API provides:

- Centralized weekly, quarterly, half-year, and annual plans.
- Weekly progress recorded inside weekly plans.
- Manually prepared periodic reports.
- Review and approval workflows.
- User synchronization from the existing SSO service.
- Explicit per-unit permissions and the `GLOBAL_ALL` and `UNIT_ALL` permission bundles.
- Audit logs, revision history, and soft deletion with reasons.

The system replaces the current practice of preparing departmental plans and reports in shared Google Docs.

## 2. Organizational scope

The system serves **11 organizational units**:

- 10 departments.
- The Gibi Gubae Secretariat office.

The unit list is stored in the local `organizational_units` table. Users may hold permissions in multiple units.

## 3. Users and authority

- Users authenticate through the existing AASTU Gibi Gubae SSO service.
- The SSO service is the source of truth for identity and SSO administrative classification.
- Overall Administrator authority is derived from the SSO `admin` field. It is not granted locally.
- Local permissions are managed in the application through explicit grants.
- Regular users have no implicit access to their own organizational unit.

Detailed rules are in [`../architecture/authentication-and-authorization.md`](../architecture/authentication-and-authorization.md).

## 4. Planning and reporting model

- Plans share one `plans` table with a `plan_type` of `WEEKLY`, `QUARTERLY`, `HALF_YEAR`, or `ANNUAL`.
- Weekly plans combine the plan and weekly progress report in one record.
- Quarterly, half-year, and annual reports are separate, manually entered records.
- Plans and reports are never automatically generated from each other.
- Periodic plans and all reports require approval.
- Unfinished weekly activities may be carried over to a later week while preserving lineage.

Detailed rules are in [`../domain/planning-rules.md`](../domain/planning-rules.md) and [`../domain/reporting-rules.md`](../domain/reporting-rules.md).

## 5. Historical accountability

- Business records are never permanently deleted; deletion is soft and requires a reason.
- Approval decisions are preserved in append-only history.
- Every action other than viewing creates an audit event in the same transaction as the business change.
- Meaningful edits create record revisions.
- Records inside ended periods and approved records cannot be modified by ordinary users; administrators may correct them with a reason.

## 6. Technology context

| Area | Decision |
|---|---|
| Backend | FastAPI |
| Language | Python 3.13+ |
| Database | PostgreSQL 18 |
| ORM | SQLAlchemy 2.x |
| Migrations | Alembic |
| Dependency management | uv |
| Configuration | Pydantic Settings |
| Validation | Pydantic |
| Testing | pytest |
| Linting | Ruff |
| Local database | Docker Compose |
| Architecture | Modular monolith |
| Authentication provider | AASTU Gibi Gubae SSO |
| Frontend | React and TypeScript (separate repository) |
| Calendar | Ethiopian calendar in the frontend; Gregorian dates stored by the backend |
| PDF generation | Frontend responsibility |

See [`../architecture/system-architecture.md`](../architecture/system-architecture.md).

## 7. Related documents

- [`functional-requirements.md`](functional-requirements.md)
- [`non-functional-requirements.md`](non-functional-requirements.md)
- [`scope-and-limitations.md`](scope-and-limitations.md)
- [`../domain/domain-model.md`](../domain/domain-model.md)
