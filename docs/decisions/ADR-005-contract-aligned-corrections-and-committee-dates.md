# ADR-005: Contract-Aligned Administrative Corrections and Committee Dates

## Status

Accepted

## Date

2027-01-02

## Context

The adopted `openapi.yaml` 0.2.0 contract is the source of truth. Two contract requirements had been missing or inconsistent in the earlier logical design:

- `ExecutiveCommittee` responses require `startDate` and `endDate`, and the reference endpoint always returns them.
- Mutating plan, activity, weekly-result, carry-over, report, and report-item requests accept `editReason` so an Overall Administrator or `GLOBAL_ALL` holder can correct an approved or ended-period record with an explicit reason. The contract also standardizes the annual-plan field as `fundingSource` with values `MEMBERS`, `SECRETARIAT`, and `BOTH`.

## Decision

1. `executive_committees.start_date` and `executive_committees.end_date` are `NOT NULL` and required in the API model; `is_active` is stored and returned as `isActive`.
2. Every affected mutating request accepts an optional `editReason` string. For corrections to approved or ended-period records, the service requires a non-blank reason:
   - Overall Administrator and `GLOBAL_ALL` holders may proceed when a reason is supplied; a missing reason returns `400 BAD_REQUEST`.
   - Blank or whitespace-only reasons are rejected by request validation with `422 VALIDATION_ERROR`.
   - Ordinary writers remain blocked from approved or ended-period records with `409 CONFLICT`.
3. Administrative corrections record the reason in `record_revisions.edit_reason` and include `editReason` in `activity_logs.details` when supplied.
4. The annual-plan funding field is `funding_source` in the database and `fundingSource` in the API, with the enum values `MEMBERS`, `SECRETARIAT`, and `BOTH`.

## Alternatives considered

### Keep committee dates nullable and omit them when unknown
- Rejected: conflicts with the adopted contract and would force frontend null handling that the contract does not define. Reference data must always provide committee dates.

### Require `editReason` only in the service layer
- Rejected: missing reasons on correction still return `400 BAD_REQUEST`, but whitespace-only input should be rejected consistently with other required text fields as `422 VALIDATION_ERROR` before reaching business logic.

### Store the reason only in `record_revisions`
- Rejected: the audit log is the primary accountability timeline; including the reason there keeps administrative corrections visible without joining revisions.

## Consequences

- Migration `0003_domain_tables` creates required committee date columns.
- Clients correcting approved or ended records must send a meaningful `editReason`; API schemas document the field and enforce `minLength` and non-blank validation.
- Database and API naming for annual-plan funding uses `funding_source` / `fundingSource`.
