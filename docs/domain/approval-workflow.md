# Approval Workflow

**Status:** `CONFIRMED`.

## 1. Applicability

- Quarterly, half-year, and annual plans require approval.
- Quarterly, half-year, and annual reports require approval.
- Weekly plans do not use the approval workflow; weekly progress is recorded inside the weekly plan.
- Plan approval and report approval are independent permissions: `APPROVE_PLANS` and `APPROVE_REPORTS`.

## 2. Statuses

| Status | Meaning |
|---|---|
| `DRAFT` | Being prepared |
| `PENDING` | Submitted and waiting for review |
| `RETURNED_FOR_CORRECTION` | Returned to the author for correction |
| `APPROVED` | Approved by an authorized user |

## 3. Allowed transitions

| From | Action | To | Actor requirement | Notes |
|---|---|---|---|---|
| `DRAFT` | Submit | `PENDING` | Author/unit write access through service | Record submission in history |
| `RETURNED_FOR_CORRECTION` | Resubmit | `PENDING` | Author/unit write access through service | New history submission entry |
| `PENDING` | Approve | `APPROVED` | `APPROVE_PLANS` or `APPROVE_REPORTS` in the unit (or higher authority) | Append approval history |
| `PENDING` | Return for correction | `RETURNED_FOR_CORRECTION` | Relevant approval permission | Reason is required; append history |

Any other transition must be rejected by the service layer.

## 4. Approval process

1. Author creates a record in `DRAFT`.
2. Author submits it; status becomes `PENDING`.
3. Authorized reviewer reviews it.
4. Reviewer approves or returns it for correction.
5. A return-for-correction decision requires a reason.
6. Author corrects and resubmits; status returns to `PENDING`.
7. Authorized reviewer approves it.

## 5. Self-approval

Whether a user may approve their own submitted plan or report is `OPEN` (see [`../api/open-decisions.md`](../api/open-decisions.md), API-01). The safe proposed default is to prohibit self-approval until explicitly confirmed; do not implement a looser rule without confirmation.

## 6. Approval history

Every submission, approval, and return-for-correction decision appends to `approval_history` with:

- `record_type`: `PLAN` or `REPORT`.
- `record_id`.
- `action`: `SUBMITTED`, `APPROVED`, or `RETURNED_FOR_CORRECTION`.
- `performed_by` user.
- `reason` (required for `RETURNED_FOR_CORRECTION`, otherwise optional/nullable).
- `created_at`.

Rules:

- History is append-only; resubmissions add new entries.
- Previous history must never be overwritten.
- The polymorphic target must be validated by the application to exist and match `record_type`.
- Approval and status changes occur in one transaction with the corresponding audit event.

## 7. Enforcement

- Dedicated application services enforce valid transitions and authorization.
- Clients cannot set status arbitrarily through ordinary plan/report update requests.
- Frontend controls are only for user experience; backend enforcement is authoritative.
