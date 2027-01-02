# Architecture Decision Records

ADRs record significant technical decisions, their context, alternatives, and consequences. Do not rewrite accepted ADRs to hide history; when a decision changes, write a new ADR that supersedes the old one.

| ADR | Title | Status |
|---|---|---|
| [ADR-001](ADR-001-modular-monolith.md) | Modular monolith architecture | Accepted |
| [ADR-002](ADR-002-session-management.md) | Server-side session management instead of JWT | Accepted |
| [ADR-003](ADR-003-permission-model.md) | Scoped explicit permission model with SSO-derived administrators | Accepted |
| [ADR-004](ADR-004-postgresql.md) | PostgreSQL 18 as the database | Accepted |
| [ADR-005](ADR-005-contract-aligned-corrections-and-committee-dates.md) | Contract-aligned administrative corrections and committee dates | Accepted |
| [ADR-006](ADR-006-csrf-origin-validation.md) | CSRF origin validation as the safe default | Accepted |

## Status lifecycle

`Proposed` → `Accepted` → (`Superseded by ADR-XXX` or `Deprecated`)
