# ADR-003: Scoped Explicit Permission Model with SSO-Derived Overall Administrator

## Status

Accepted

## Date

2027-01-01

## Context

The system has 11 organizational units, users with differing responsibilities, and an external SSO that returns both a `role` (`member`, `student`) and an `admin` field (`null` when not an administrator). Observed non-null values included `sub_admin`, `admin`, and `super_admin`; observed administrators all had `role: student`, so ordinary role does not indicate application authority.

Requirements called for:

- One highest authority derived from SSO.
- Scoped permission bundles (`GLOBAL_ALL` and `UNIT_ALL`) without creating more Overall Administrators.
- Per-unit access with no implicit access to one's own unit.
- Separation of plan approval and report approval.
- No deny/exclusion rules in the MVP.
- Auditable permission assignment.

## Decision

1. Overall Administrator authority is derived solely from SSO `admin`: any non-null `admin` value maps to the same Overall Administrator authority, persisted as the boolean `is_admin = true`; null or missing means not an administrator. SSO `role` is ignored and not stored. Administrator authority cannot be granted or revoked locally.
2. Local permissions are stored as explicit, historical grants in `user_permissions` with unit scope except `GLOBAL_ALL`; revocation records `revoked_at`/`revoked_by` and never deletes the grant row.
3. Supported permissions: `READ`, `WRITE`, `APPROVE_PLANS`, `APPROVE_REPORTS`, `ASSIGN_PERMISSIONS`, `UNIT_ALL`, `GLOBAL_ALL`.
4. `GLOBAL_ALL` is an ordinary locally stored permission bundle that provides almost all application capabilities across all units. A `GLOBAL_ALL` holder can read/create/update eligible records, approve/return plans and reports, manage unit-scoped permissions, and grant/revoke `UNIT_ALL` and individual unit permissions including `ASSIGN_PERMISSIONS` across all units. A `GLOBAL_ALL` holder cannot grant or revoke `GLOBAL_ALL` for any user. Only an SSO-derived Overall Administrator can grant or revoke `GLOBAL_ALL`.
5. `UNIT_ALL` is a locally stored permission bundle providing every applicable unit-level capability in one unit (`READ`, `WRITE`, `APPROVE_PLANS`, `APPROVE_REPORTS`, `ASSIGN_PERMISSIONS`), including managing individual unit-scoped permissions within that unit (`CONFIRMED`). It cannot grant/revoke `UNIT_ALL` or `GLOBAL_ALL` or act outside the unit.
6. No user may modify their own permissions, including an Overall Administrator or a bundle holder.
7. No separate administrator-assignment or permission-bundle table/entity; no DENY/exclusion mechanism in the MVP.

## Alternatives considered

### Fixed local roles (`admin`, `manager`, `member`)
- Rejected: not granular enough for per-unit plans/reports, separate approval permissions, and multiple-unit assignments.

### Locally grantable Overall Administrator status
- Rejected: conflicts with SSO as source of truth and creates authority drift.

### DENY/exclusion rules
- Rejected for MVP: increases complexity of precedence and effective-permission calculation.

## Consequences

- Overall Administrator authority, `GLOBAL_ALL`, and `UNIT_ALL` remain distinct concepts and must not be represented as interchangeable roles.
- Effective permissions are computed centrally from SSO status + local grants/bundles.
- SSO synchronization can revoke Overall Administrator authority while retaining local grants; local permissions can never change Overall Administrator status.
- Grant/revoke rules must be enforced in services and tested, including no self-modification and GLOBAL_ALL holders being unable to grant/revoke GLOBAL_ALL; whether a holder of only `ASSIGN_PERMISSIONS` may grant/revoke `ASSIGN_PERMISSIONS` itself remains `OPEN`.
- Permission changes require audit events in the same transaction.
