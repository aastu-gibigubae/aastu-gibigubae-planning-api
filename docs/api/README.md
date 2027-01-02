# API documentation guide

## Which document should I read?

| Task | Read |
|---|---|
| Understand the API as a whole | `endpoint-inventory.md` |
| Sign-in, cookies, sessions, `/me` | `authentication.md` |
| Search users and manage permissions | `users-and-permissions.md` |
| Create plans and manage weekly activities | `planning.md` |
| Enter quarterly, half-year, and annual reports | `reporting.md` and `../domain/report-template-proposal.md` |
| Submit, approve, or return records | `approvals.md` |
| Inspect logs and revisions | `audit-and-revisions.md` |
| Understand pagination, errors, IDs, dates | `conventions.md` |
| Resolve undecided policies | `open-decisions.md` |

## Contract hierarchy

1. `../../openapi.yaml` defines the HTTP-level contract.
2. The guides define authorization and business semantics.
3. Domain requirements define what the institution needs.

The OpenAPI document must not be treated as a substitute for business requirements. Any approved change to a request/response shape must update the YAML and the relevant guide together.
