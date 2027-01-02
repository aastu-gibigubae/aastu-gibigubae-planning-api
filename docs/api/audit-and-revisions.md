# Audit logs, deletion history, and revisions

## Activity logs

Record every non-read business action, including:

- Create/update/soft-delete of plans, activities, reports, and report items.
- Submission, approval, and return-for-correction.
- Permission grants and revocations.
- SSO synchronization changes that affect a user's SSO administrator classification.

Each event should capture actor, action, target record type/ID, unit where applicable, timestamp, and structured metadata. Never store passwords, SSO access tokens, local session tokens, or other secrets.

## Revisions

A meaningful edit creates a revision with before/after JSON snapshots, editor, revision number, optional/required edit reason, and timestamp. Snapshots must exclude secrets and must be generated consistently. Detailed revision history is initially restricted to Overall Administrator and `GLOBAL_ALL` holders; ordinary users see only a generic `hasBeenEdited` indicator.

## Soft deletion

- Business records are never hard-deleted through the API.
- Deletion requires a non-empty reason and actor attribution.
- Store deletion state on the business record for efficient filtering and preserve a deletion-history record.
- “Entered by mistake” may be provided as a user-interface preset, not as an automatically assumed reason.
- Permission revocation is also historical; it must not hard-delete the grant row.

## Transactional integrity

The business mutation, revision/deletion history, and corresponding audit log must be written in one database transaction. If any part fails, roll back the whole operation.
