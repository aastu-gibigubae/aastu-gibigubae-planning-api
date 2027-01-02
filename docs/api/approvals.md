# Approval API

## Submission

- `POST /plans/{planId}/submit` submits or resubmits quarterly, half-year, or annual plans.
- `POST /reports/{reportId}/submit` submits or resubmits reports.
- Submission is allowed from `DRAFT` or `RETURNED_FOR_CORRECTION` only.
- Submission changes status to `PENDING` and records an immutable `SUBMITTED` event.
- Weekly plans do not use this approval workflow.

## Approval queue

`GET /approvals` returns pending plans and reports the caller is authorized to review. A plan requires `APPROVE_PLANS`; a report requires `APPROVE_REPORTS`. A broader `UNIT_ALL`, `GLOBAL_ALL`, or Overall Administrator authority satisfies these capabilities within its scope.

## Decision

- `POST /plans/{planId}/decision` accepts `APPROVE` or `RETURN_FOR_CORRECTION`.
- `POST /reports/{reportId}/decision` accepts the same decisions.
- `APPROVE` moves `PENDING` to `APPROVED`.
- `RETURN_FOR_CORRECTION` moves `PENDING` to `RETURNED_FOR_CORRECTION` and requires a non-empty reason.
- A decision is valid only while the record is `PENDING`.
- Every decision creates an approval-history entry with actor, action, previous/new status, reason where applicable, and timestamp.

## Self-approval

The requirements available so far do not settle whether a user may approve their own submission. The safe proposed default is to prohibit self-approval. This must be confirmed before implementation; do not let the frontend decide this policy.
