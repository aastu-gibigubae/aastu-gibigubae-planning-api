# Database Design

**Status:** Logical design `CONFIRMED` and implemented in migrations `0001_permission_foundation` through `0004_event_timestamps`. Field names below use database naming; the API contract (`openapi.yaml`) exposes camelCase equivalents. This design supersedes the earlier 14-table design.

## 1. Overview

PostgreSQL 18 is the database. The schema has **13 core tables**:

| Table | Responsibility |
|---|---|
| `users` | Local users synchronized with SSO |
| `organizational_units` | The 11 organizational units |
| `user_permissions` | Local permission grants and bundles |
| `user_sessions` | Application sessions |
| `plans` | Weekly, quarterly, half-year, and annual plans |
| `plan_items` | Activities belonging to plans |
| `executive_committees` | Executive committees associated with annual plans |
| `reports` | Quarterly, half-year, and annual reports |
| `report_items` | Activities and measurements within reports |
| `approval_history` | Submission and approval history |
| `activity_logs` | Record of actions performed |
| `deletion_records` | Soft-deletion reasons and details |
| `record_revisions` | Historical versions of modified records |

Overall Administrator status is derived from synced SSO `admin` classification and stored on `users` (`is_overall_administrator`, `sso_admin_level`). `GLOBAL_ALL` and `UNIT_ALL` are ordinary local permission bundles stored in `user_permissions`; they are not administrator roles and do not create a local Overall Administrator. No separate assignment or bundle entity is needed.

## 2. `users`

| Field | Type | Constraints / Description |
|---|---|---|
| `id` | UUID | Primary key |
| `sso_user_id` | VARCHAR | Unique, not null |
| `student_id` | VARCHAR | Nullable; SSO student identifier |
| `full_name` | VARCHAR | Not null |
| `first_name` | VARCHAR | Nullable |
| `father_name` | VARCHAR | Nullable |
| `grandfather_name` | VARCHAR | Nullable |
| `phone_number` | VARCHAR | Nullable |
| `department_name` | VARCHAR | Nullable |
| `sub_department_name` | VARCHAR | Nullable |
| `sso_role` | VARCHAR | SSO role value (`member`, `student`, etc.) |
| `sso_admin_level` | VARCHAR | Raw SSO admin classification (`sub_admin`, `admin`, `super_admin`, or null) |
| `is_overall_administrator` | BOOLEAN | Derived from authoritative SSO `admin` classification; not locally editable |
| `is_active` | BOOLEAN | Whether the local user is active |
| `last_sign_in_at` | TIMESTAMPTZ | Nullable |
| `last_sso_sync_at` | TIMESTAMPTZ | Nullable |
| `created_at` | TIMESTAMPTZ | Creation timestamp |
| `updated_at` | TIMESTAMPTZ | Last update timestamp |

Rules:

- `sso_user_id` is unique; each local user corresponds to one SSO identity.
- SSO administrative classification is synchronized; local users cannot be made Overall Administrators.
- Losing Overall Administrator status sets `is_overall_administrator` false but preserves other local permissions and history.
- Users are not hard-deleted because historical records reference them.

## 3. `organizational_units`

| Field | Type | Constraints / Description |
|---|---|---|
| `id` | UUID | Primary key |
| `code` | VARCHAR | Unique, not null |
| `name` | VARCHAR | Not null |
| `sso_name` | VARCHAR | Nullable, for SSO mapping |
| `is_active` | BOOLEAN | Default true |
| `created_at` | TIMESTAMPTZ | Creation timestamp |
| `updated_at` | TIMESTAMPTZ | Last update timestamp |

Rules:

- Codes are unique.
- Initial dataset has 11 units (10 departments + Gibi Gubae Secretariat office).
- Units with business records must not be hard-deleted.

## 4. `user_permissions`

| Field | Type | Constraints / Description |
|---|---|---|
| `id` | UUID | Primary key |
| `user_id` | UUID | FK `users.id`, not null |
| `unit_id` | UUID | Nullable FK `organizational_units.id` |
| `permission_code` | VARCHAR / ENUM | Permission identifier |
| `granted_by` | UUID | FK `users.id`, not null |
| `granted_at` | TIMESTAMPTZ | Grant timestamp |
| `revoked_at` | TIMESTAMPTZ | Nullable; revocation timestamp |
| `revoked_by` | UUID | Nullable FK `users.id`; required with `revoked_at` |

Supported values:

```text
READ
WRITE
APPROVE_PLANS
APPROVE_REPORTS
ASSIGN_PERMISSIONS
UNIT_ALL
GLOBAL_ALL
```

Scope rules:

| Permission | `unit_id` |
|---|---|
| `READ` | Required |
| `WRITE` | Required |
| `APPROVE_PLANS` | Required |
| `APPROVE_REPORTS` | Required |
| `ASSIGN_PERMISSIONS` | Required |
| `UNIT_ALL` | Required |
| `GLOBAL_ALL` | Must be NULL |

Constraints and assignment rules:

- No duplicate active grant for the same permission in the same unit.
- `GLOBAL_ALL` must have `unit_id IS NULL`.
- `UNIT_ALL` and individual unit permissions require non-null `unit_id`.
- Active uniqueness uses partial unique indexes for global and unit-scoped grants (`revoked_at IS NULL`) so a revoked grant can be re-granted while history is preserved.
- `granted_by` records who granted the permission; a user cannot grant to themselves or modify their own permissions.
- Revocation sets `revoked_at`/`revoked_by`; rows are never hard-deleted. `revoked_by` cannot equal `user_id`.
- Grant/revoke authority follows [`../architecture/authentication-and-authorization.md`](../architecture/authentication-and-authorization.md). Only an SSO-derived Overall Administrator can grant or revoke `GLOBAL_ALL`; a `GLOBAL_ALL` holder cannot.
- `UNIT_ALL` includes every applicable unit-level permission (`READ`, `WRITE`, `APPROVE_PLANS`, `APPROVE_REPORTS`, `ASSIGN_PERMISSIONS`) within its unit.
- `GLOBAL_ALL` is an ordinary local permission bundle, not an Overall Administrator role and not an SSO status.
- No DENY/exclusion permissions exist in the MVP.
- Permission assignment/revocation is recorded in `activity_logs`.

## 5. `user_sessions`

| Field | Type | Constraints / Description |
|---|---|---|
| `id` | UUID | Primary key |
| `user_id` | UUID | FK `users.id`, not null |
| `token_hash` | VARCHAR | Unique, not null |
| `expires_at` | TIMESTAMPTZ | Not null |
| `revoked_at` | TIMESTAMPTZ | Nullable |
| `created_at` | TIMESTAMPTZ | Creation timestamp |
| `last_used_at` | TIMESTAMPTZ | Nullable |

Rules:

- Tokens are cryptographically secure and opaque; only hashes are stored.
- Expiration and revocation are supported.
- Raw session tokens are never stored.
- Final frontend transport mechanism is `OPEN`; backend currently uses an HttpOnly cookie (ADR-002).

## 6. `plans`

| Field | Type | Constraints / Description |
|---|---|---|
| `id` | UUID | Primary key |
| `unit_id` | UUID | FK `organizational_units.id`, not null |
| `plan_type` | VARCHAR / ENUM | `WEEKLY`, `QUARTERLY`, `HALF_YEAR`, `ANNUAL` |
| `year` | INTEGER | Ethiopian planning year |
| `start_date` | DATE | Period start (Gregorian) |
| `end_date` | DATE | Period end (Gregorian) |
| `period_number` | INTEGER | Quarter or half-year number; nullable |
| `status` | VARCHAR / ENUM | `DRAFT`, `PENDING`, `RETURNED_FOR_CORRECTION`, `APPROVED`; null for weekly plans |
| `executive_committee_id` | UUID | Nullable FK `executive_committees.id`; required for annual plans |
| `budget_amount` | NUMERIC | Nullable; annual plans only |
| `funding_source` | VARCHAR / ENUM | Nullable; `MEMBERS`, `SECRETARIAT`, `BOTH`; annual plans only (API: `fundingSource`) |
| `created_by` | UUID | FK `users.id`, not null |
| `has_been_edited` | BOOLEAN | Default false; true after a meaningful edit |
| `created_at` | TIMESTAMPTZ | Creation timestamp |
| `updated_at` | TIMESTAMPTZ | Last update timestamp |
| `deleted_at` | TIMESTAMPTZ | Nullable |
| `deleted_by` | UUID | Nullable FK `users.id` |

Rules:

- All plans belong to one organizational unit.
- Weekly plans require start/end dates; non-overlap/duplicate rules apply to non-deleted weekly plans per unit.
- Quarterly `period_number` is 1–4; half-year is 1–2; weekly/annual must be null.
- Annual plans require an executive committee and budget fields; budget fields are not applicable to non-annual plans.
- Weekly plans combine planning and progress; weekly progress is not a separate report.
- Soft-deleted plans are excluded from normal queries.
- Year/period boundary conventions are `OPEN`.

## 7. `plan_items`

| Field | Type | Constraints / Description |
|---|---|---|
| `id` | UUID | Primary key |
| `plan_id` | UUID | FK `plans.id`, not null |
| `title` | TEXT | Activity description |
| `description` | TEXT | Nullable |
| `indicator` | TEXT | Nullable |
| `completion_status` | VARCHAR / ENUM | Weekly completion status; null until recorded |
| `completion_percentage` | NUMERIC | Nullable; validated 0–100 and consistent with `completion_status` |
| `progress_notes` | TEXT | Nullable |
| `incomplete_reason` | TEXT | Nullable; required when status is `PARTIALLY_COMPLETED` or `NOT_COMPLETED` |
| `carried_over_from_id` | UUID | Nullable self-referencing FK `plan_items.id` |
| `has_been_edited` | BOOLEAN | Default false; true after a meaningful edit |
| `created_at` | TIMESTAMPTZ | Creation timestamp |
| `updated_at` | TIMESTAMPTZ | Last update timestamp |
| `deleted_at` | TIMESTAMPTZ | Nullable |
| `deleted_by` | UUID | Nullable FK `users.id` |

Rules:

- An activity belongs to exactly one plan; a plan can have multiple activities.
- Carry-over references the immediate predecessor and preserves lineage across weeks.
- Deleting an activity requires a reason and must not erase historical information/lineage.
- Additional activity fields may be added when actual plan templates require them; do not invent them now.

## 8. `executive_committees`

| Field | Type | Constraints / Description |
|---|---|---|
| `id` | UUID | Primary key |
| `name` | VARCHAR | Not null |
| `start_date` | DATE | Not null; required by the API contract |
| `end_date` | DATE | Not null; required by the API contract |
| `is_active` | BOOLEAN | Default true |
| `created_at` | TIMESTAMPTZ | Creation timestamp |
| `updated_at` | TIMESTAMPTZ | Last update timestamp |

Rules:

- An executive committee is an organizational entity, not necessarily a user account.
- `start_date` and `end_date` are required to match the `ExecutiveCommittee` contract schema.
- Annual plans reference the responsible committee.
- One committee may be associated with multiple annual plans across units.
- A committee-members table is not required in the initial MVP.

## 9. `reports`

| Field | Type | Constraints / Description |
|---|---|---|
| `id` | UUID | Primary key |
| `unit_id` | UUID | FK `organizational_units.id`, not null |
| `report_type` | VARCHAR / ENUM | `QUARTERLY`, `HALF_YEAR`, `ANNUAL` |
| `year` | INTEGER | Ethiopian reporting year |
| `start_date` | DATE | Period start |
| `end_date` | DATE | Period end |
| `period_number` | INTEGER | Nullable; validated by report type |
| `executive_summary` | TEXT | Nullable |
| `not_completed_percentage` | NUMERIC | Nullable; 0–100 overall assessment |
| `measurement_method` | TEXT | Nullable; explanation for the assessment |
| `status` | VARCHAR / ENUM | `DRAFT`, `PENDING`, `RETURNED_FOR_CORRECTION`, `APPROVED` |
| `created_by` | UUID | FK `users.id`, not null |
| `has_been_edited` | BOOLEAN | Default false; true after a meaningful edit |
| `created_at` | TIMESTAMPTZ | Creation timestamp |
| `updated_at` | TIMESTAMPTZ | Last update timestamp |
| `deleted_at` | TIMESTAMPTZ | Nullable |
| `deleted_by` | UUID | Nullable FK `users.id` |

Rules:

- Reports are separate from plans and are manually entered.
- Reports belong to one unit and require approval.
- Reports are never auto-generated from weekly plans.
- Exact report fields/items are finalized after templates are reviewed (`OPEN`).

## 10. `report_items`

| Field | Type | Constraints / Description |
|---|---|---|
| `id` | UUID | Primary key |
| `report_id` | UUID | FK `reports.id`, not null |
| `category` | VARCHAR / ENUM | `PLANNED_ACTIVITY`, `UNPLANNED_ACTIVITY`, `INDICATOR` |
| `title` | TEXT | Item description |
| `description` | TEXT | Nullable |
| `indicator` | TEXT | Nullable |
| `status` | VARCHAR / ENUM | `COMPLETED`, `PARTIALLY_COMPLETED`, `NOT_COMPLETED` |
| `completion_percentage` | NUMERIC | Not null; validated 0–100 and consistent with `status` |
| `reason` | TEXT | Nullable; required when status is `PARTIALLY_COMPLETED` or `NOT_COMPLETED` |
| `measurement_method` | TEXT | Nullable |
| `has_been_edited` | BOOLEAN | Default false; true after a meaningful edit |
| `created_at` | TIMESTAMPTZ | Creation timestamp |
| `updated_at` | TIMESTAMPTZ | Last update timestamp |
| `deleted_at` | TIMESTAMPTZ | Nullable |
| `deleted_by` | UUID | Nullable FK `users.id` |

Rules:

- A report can contain multiple items; each item belongs to one report.
- Items support completion status, measurement information, indicators, and unplanned activities via `category`.
- Required fields depend on the final report template (`OPEN`).
- This is a starting logical structure, not a substitute for the real report forms.

## 11. `approval_history`

| Field | Type | Constraints / Description |
|---|---|---|
| `id` | UUID | Primary key |
| `record_type` | VARCHAR / ENUM | `PLAN` or `REPORT` |
| `record_id` | UUID | Target record identifier |
| `action` | VARCHAR / ENUM | `SUBMITTED`, `APPROVED`, `RETURNED_FOR_CORRECTION` |
| `performed_by` | UUID | FK `users.id`, not null |
| `reason` | TEXT | Nullable; required for `RETURNED_FOR_CORRECTION` |
| `previous_status` | VARCHAR / ENUM | Nullable; status before the action |
| `new_status` | VARCHAR / ENUM | Not null; status after the action |
| `created_at` | TIMESTAMPTZ | Event timestamp |

Rules:

- Append-only; resubmissions add new entries and never overwrite history.
- Application validates the polymorphic target exists and matches `record_type`.
- Every submission, approval, and return-for-correction decision is recorded.

## 12. `activity_logs`

| Field | Type | Constraints / Description |
|---|---|---|
| `id` | UUID | Primary key |
| `user_id` | UUID | FK `users.id`, not null |
| `action` | VARCHAR | Action identifier |
| `record_type` | VARCHAR | Nullable |
| `record_id` | UUID | Nullable |
| `unit_id` | UUID | Nullable FK `organizational_units.id` |
| `details` | JSONB | Nullable; structured context such as `changedFields` or `editReason` |
| `created_at` | TIMESTAMPTZ | Event timestamp |

Rules:

- Every action other than viewing is recorded, including creations, edits, deletions, submissions, approvals, returns, permission changes, and Overall Administrator status changes.
- Written in the same transaction as the audited business operation.
- Append-only event tables (`activity_logs`, `approval_history`, `deletion_records`, `record_revisions`) default timestamps to `clock_timestamp()` so events recorded in one transaction retain distinct chronological ordering.

## 13. `deletion_records`

| Field | Type | Constraints / Description |
|---|---|---|
| `id` | UUID | Primary key |
| `record_type` | VARCHAR | Target type |
| `record_id` | UUID | Target identifier |
| `reason` | TEXT | Required |
| `deleted_by` | UUID | FK `users.id`, not null |
| `deleted_at` | TIMESTAMPTZ | Required |

Rules:

- Deletion requires a reason and records actor/time.
- Deletion must not physically remove target records.
- Target's `deleted_at`/`deleted_by` must be updated consistently (where the target supports them).
- Polymorphic target validated at application level.

## 14. `record_revisions`

| Field | Type | Constraints / Description |
|---|---|---|
| `id` | UUID | Primary key |
| `record_type` | VARCHAR | Target type |
| `record_id` | UUID | Target identifier |
| `revision_number` | INTEGER | Sequential per record |
| `edited_by` | UUID | FK `users.id`, not null |
| `edit_reason` | TEXT | Nullable; required for administrative edits to approved/expired records |
| `before_data` | JSONB | Record snapshot before the edit |
| `after_data` | JSONB | Record snapshot after the edit |
| `created_at` | TIMESTAMPTZ | Revision timestamp |

Rules:

- Every meaningful edit creates a revision with sequential numbering per record.
- Detailed revision history is administrator-only.
- Ordinary users see an Edited indicator only.
- Polymorphic target validated at application level.

## 15. Related documents

- [`entity-relationships.md`](entity-relationships.md)
- [`data-integrity.md`](data-integrity.md)
- [`../requirements/scope-and-limitations.md`](../requirements/scope-and-limitations.md)
