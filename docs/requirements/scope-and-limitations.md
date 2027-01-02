# Scope and Limitations

**Status:** `CONFIRMED` scope; open items are explicitly marked.

## 1. Included in Phase 1

- Authentication through the existing AASTU Gibi Gubae SSO system.
- Local user synchronization at sign-in and periodic directory synchronization.
- Organizational-unit management for the 11 units.
- Permission management with unit and global scopes.
- Weekly, quarterly, half-year, and annual planning.
- Weekly progress within weekly plans.
- Quarterly, half-year, and annual reporting.
- Plan and report approval workflows, including return for revision.
- Audit logging.
- Record revision history.
- Soft deletion with reasons.
- Search/filtering records by organizational unit, year, and record type.
- Amharic user interface.

## 2. Excluded from Phase 1

- Google Docs integration and importing existing documents.
- Notifications.
- English-language interface.
- Backend PDF generation; PDF export is the frontend's responsibility.
- Permission exclusions/DENY rules.
- A separate weekly report entity.
- Automatic generation of reports from weekly progress.
- Separate local administrator-assignment tables/entities or locally granted Overall Administrator status.
- Microservices, Redis, Kafka, or Kubernetes.

## 3. Current architecture constraints

- The backend is a modular monolith (FastAPI + PostgreSQL + SQLAlchemy + Alembic).
- PostgreSQL 18 is required; MySQL and SQLite are not supported.
- Authentication uses server-side application sessions rather than JWT.
- The frontend uses the Ethiopian calendar and converts dates to Gregorian before API calls.
- The API contract (`openapi.yaml`) is the source of truth for HTTP changes.

## 4. Open questions

These items must be resolved before the affected functionality is finalized. They are not assumptions.

| ID | Question | Status |
|---|---|---|
| OQ-01 | SSO `admin` mapping: any non-null `admin` value grants the same Overall Administrator authority; null or missing means not an administrator. | `CONFIRMED` |
| OQ-02 | Can a user with `ASSIGN_PERMISSIONS` grant or revoke `ASSIGN_PERMISSIONS` for another user, or only ordinary individual unit permissions? | `OPEN` |
| OQ-03 | Does `UNIT_ALL` automatically include `ASSIGN_PERMISSIONS`? | `CONFIRMED` — yes, along with `READ`, `WRITE`, `APPROVE_PLANS`, and `APPROVE_REPORTS`, within that unit. |
| OQ-04 | Exact quarterly, half-year, and annual report templates and required fields. | `OPEN` — provisional report schema only. |
| OQ-05 | Final frontend session transport mechanism (backend currently implements HttpOnly session cookie; see ADR-002). | `OPEN` for frontend confirmation |
| OQ-06 | SSO directory pagination and completeness. | `OPEN` |
| OQ-07 | Exact period boundary conventions for weekly, quarterly, half-year, and annual records. | `OPEN` |
| OQ-08 | Performance/availability targets. | `OPEN` — no numbers specified |
| OQ-09 | Hosting provider support for Python/FastAPI and PostgreSQL. | `OPEN` |

## 5. Implementation rule

Do not invent missing business rules. Keep unresolved decisions configurable or defer the affected functionality until clarified. See [`../../AGENTS.md`](../../AGENTS.md).
