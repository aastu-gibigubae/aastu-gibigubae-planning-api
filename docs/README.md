# Documentation Guide

This repository uses modular documentation. Each document has one responsibility and one authoritative source of truth. Do not duplicate rules across documents; link to the owning document instead.

## Status labels

| Label | Meaning |
|---|---|
| `CONFIRMED` | Explicitly agreed and authoritative |
| `PROPOSED` | Recommended, not yet approved |
| `OPEN` | Requires a decision before the affected feature is finalized |
| `IMPLEMENTED` | Implemented and verified in the codebase |

## Start here

Before making changes:

1. Read [`../AGENTS.md`](../AGENTS.md).
2. Read [`requirements/overview.md`](requirements/overview.md).
3. Read [`architecture/backend-architecture.md`](architecture/backend-architecture.md).

## Reading map

| Working on | Read |
|---|---|
| Product scope, users, overall requirements | `requirements/` |
| Domain concepts and business rules | `domain/` |
| System/backend structure | `architecture/system-architecture.md`, `architecture/backend-architecture.md` |
| SSO, sessions, permissions, authorization | `architecture/authentication-and-authorization.md` |
| Database models, relationships, constraints | `database/` |
| HTTP conventions and OpenAPI contract | `api/` and `../openapi.yaml` |
| Local setup, standards, testing, roadmap | `development/` |
| Why technical decisions were made | `decisions/` |

## Document index

### Requirements

- [`requirements/overview.md`](requirements/overview.md) — project purpose, context, and system overview.
- [`requirements/functional-requirements.md`](requirements/functional-requirements.md) — what the system must do.
- [`requirements/non-functional-requirements.md`](requirements/non-functional-requirements.md) — security, integrity, maintainability, localization, and operational requirements.
- [`requirements/scope-and-limitations.md`](requirements/scope-and-limitations.md) — Phase 1 scope, exclusions, and unresolved questions.

### Domain

- [`domain/domain-model.md`](domain/domain-model.md) — core entities and concepts.
- [`domain/planning-rules.md`](domain/planning-rules.md) — weekly, quarterly, half-year, and annual planning business rules.
- [`domain/reporting-rules.md`](domain/reporting-rules.md) — periodic report contents, completion rules, and reporting constraints.
- [`domain/report-template-proposal.md`](domain/report-template-proposal.md) — proposed report template for institutional review (`PROPOSED`).
- [`domain/approval-workflow.md`](domain/approval-workflow.md) — statuses, transitions, self-approval, and approval history.

### Architecture

- [`architecture/system-architecture.md`](architecture/system-architecture.md) — modular monolith and module responsibilities.
- [`architecture/backend-architecture.md`](architecture/backend-architecture.md) — FastAPI layering, services, database access, and transactions.
- [`architecture/authentication-and-authorization.md`](architecture/authentication-and-authorization.md) — SSO integration, local sessions, permission model, and enforcement.

### Database

- [`database/database-design.md`](database/database-design.md) — the 13 core tables and their fields.
- [`database/entity-relationships.md`](database/entity-relationships.md) — relationships and cardinalities.
- [`database/data-integrity.md`](database/data-integrity.md) — constraints, indexes, transactions, soft deletion, and historical preservation.

### API

- [`api/README.md`](api/README.md) — API documentation guide and contract hierarchy.
- [`api/endpoint-inventory.md`](api/endpoint-inventory.md) — every exposed endpoint and its access rules.
- [`api/authentication.md`](api/authentication.md) — SSO sign-in, local sessions, cookies, and SSO synchronization.
- [`api/users-and-permissions.md`](api/users-and-permissions.md) — permission model and grant/revoke behavior.
- [`api/planning.md`](api/planning.md) — plans, activities, carry-over, editing, and deletion.
- [`api/reporting.md`](api/reporting.md) — periodic reports and report items.
- [`api/approvals.md`](api/approvals.md) — submission, approval queue, decisions, and history.
- [`api/audit-and-revisions.md`](api/audit-and-revisions.md) — activity logs, revisions, and soft deletion.
- [`api/conventions.md`](api/conventions.md) — IDs, dates, pagination, status codes, errors, and mutations.
- [`api/open-decisions.md`](api/open-decisions.md) — unresolved API/policy decisions (`OPEN`/`PROPOSED`).

### Development

- [`development/setup.md`](development/setup.md) — local environment, database, migrations, and tests.
- [`development/coding-standards.md`](development/coding-standards.md) — Python, layering, and contribution conventions.
- [`development/testing-strategy.md`](development/testing-strategy.md) — what to test and how.
- [`development/implementation-roadmap.md`](development/implementation-roadmap.md) — required implementation order.
- [`development/performance-backlog.md`](development/performance-backlog.md) — deferred performance optimizations.

### Decisions

See [`decisions/README.md`](decisions/README.md) for the ADR index.

### Existing agreements

- [`WORKING_AGREEMENT.md`](WORKING_AGREEMENT.md) — contract-first workflow and Git conventions.

## Updating documentation

- If a rule changes, update its owning document first, then update every link or summary that refers to it.
- Do not present an `OPEN` or `PROPOSED` decision as confirmed.
- Record significant technical decisions as ADRs in `decisions/`; do not rewrite old ADRs to hide history.
