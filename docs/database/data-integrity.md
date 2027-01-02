# Data Integrity and Constraints

**Status:** Rules `CONFIRMED`; permission constraints are implemented in `0001_permission_foundation`, and remaining constraint names are finalized with their migrations.

## 1. Structural integrity

Use:

- Primary keys (UUID).
- Foreign keys preserving relationships to users, units, plans, reports, committees.
- Unique constraints (e.g., `users.sso_user_id`, `organizational_units.code`, `user_sessions.token_hash`).
- Check constraints (enumerated values, percentage range, type-specific fields).
- Indexes on foreign keys and common filters (unit, year/period, record type).
- Date-range exclusion constraint for weekly plan overlap per unit where practical.

## 2. Permission constraints

Supported values: `READ`, `WRITE`, `APPROVE_PLANS`, `APPROVE_REPORTS`, `ASSIGN_PERMISSIONS`, `UNIT_ALL`, `GLOBAL_ALL`.

- Unit-scoped permissions require `unit_id IS NOT NULL`.
- `GLOBAL_ALL` requires `unit_id IS NULL`.
- `UNIT_ALL` requires `unit_id IS NOT NULL`.
- No duplicate active grant for the same user/unit/permission (`revoked_at IS NULL`).
- Because PostgreSQL treats NULLs as distinct in unique constraints, active `GLOBAL_ALL` uniqueness uses the partial unique index `uq_user_permissions_active_global` on `(user_id, permission_code)` where `unit_id IS NULL AND revoked_at IS NULL`.
- Active unit-scoped uniqueness uses `uq_user_permissions_active_unit` on `(user_id, unit_id, permission_code)` where `unit_id IS NOT NULL AND revoked_at IS NULL`.
- Revocation records `revoked_at` and `revoked_by`; revocation rows are preserved for history and can be re-granted.
- Every local assignment records `granted_by`; the database rejects self-grants (`user_id <> granted_by`) and self-revocations (`revoked_by <> user_id`), and service rules reject any self-modification.
- `GLOBAL_ALL` and `UNIT_ALL` are ordinary permission bundles in this table, not administrator roles or assignments; there is no separate bundle/assignment table.
- No DENY/exclusion entries.

## 3. Planning constraints

- Plan type in `WEEKLY`, `QUARTERLY`, `HALF_YEAR`, `ANNUAL`.
- Status in `DRAFT`, `PENDING`, `RETURNED_FOR_CORRECTION`, `APPROVED`.
- Weekly plans: `start_date`/`end_date` required and ordered; no overlap/duplicate for the same unit among non-deleted plans. Preferred PostgreSQL enforcement uses an exclusion constraint on `(unit_id, daterange(start_date, end_date, '[]'))` where `plan_type = 'WEEKLY'` and `deleted_at IS NULL`.
- Quarterly `period_number BETWEEN 1 AND 4`.
- Half-year `period_number BETWEEN 1 AND 2`.
- Weekly/annual `period_number IS NULL`.
- Annual plans require `executive_committee_id` and budget fields; budget fields must be null for non-annual plans.
- `funding_source` in `MEMBERS`, `SECRETARIAT`, `BOTH` when present (API: `fundingSource`).
- Carry-over FK references `plan_items.id`; self/cyclic chains must be prevented by service validation.
- Soft-deleted plans/items excluded from normal queries.

## 4. Reporting constraints

- `report_type` in `QUARTERLY`, `HALF_YEAR`, `ANNUAL`.
- Status values match the shared approval workflow.
- `completion_percentage` between 0 and 100 when present.
- Type-specific period number checks mirror plan rules (quarter 1–4, half-year 1–2, annual null) where applicable.
- Exact required fields remain `OPEN` pending templates; do not invent them.

## 5. Approval constraints

- `record_type` in `PLAN`, `REPORT`.
- `action` in `SUBMITTED`, `APPROVED`, `RETURNED_FOR_CORRECTION`.
- `reason` required when `action = 'RETURNED_FOR_CORRECTION'`.
- History is append-only; no updates/deletes.
- Only dedicated services transition plan/report status.

## 6. Soft deletion and history

- Business records are never hard-deleted.
- Deletion creates a `deletion_records` row with reason, actor, timestamp, and updates target `deleted_at`/`deleted_by` consistently.
- Deletion failure must not leave partial updates; use one transaction.
- Revisions store JSONB snapshots with sequential `revision_number` per record.
- Revision numbering uniqueness: unique `(record_type, record_id, revision_number)`.
- Administrator corrections of approved/expired records require `edit_reason`.
- Audit and revision writes occur in the same transaction as the business operation.

## 7. Referential integrity and retention

- Users and organizational units referenced by history are never hard-deleted.
- Historical approvals, activity logs, deletion records, and revisions are retained.
- Polymorphic target references are validated at the application layer before writes.

## 8. Transaction boundaries

| Operation | Must be in one transaction |
|---|---|
| Create/update/soft-delete record + activity log (+ revision for meaningful edit) | Yes |
| Submit/approve/return + status update + approval history + activity log | Yes |
| Grant/revoke permission + activity log | Yes |
| SSO sync Overall Administrator status change + activity log | Yes, when change is applied |
| Soft delete + deletion record + target flags + activity log | Yes |

A failed operation must roll back its audit events with it.

## 9. Implementation notes

- Prefer database constraints for structural rules and service checks for contextual authorization/multi-record validation.
- Validate period numbers and budget fields via check constraints and/or services; duplicate validation is acceptable for integrity.
- Verify constraints with PostgreSQL-backed tests. See [`../development/testing-strategy.md`](../development/testing-strategy.md).
