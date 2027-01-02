# Functional Requirements

**Status:** `CONFIRMED` unless marked otherwise.

## 1. Authentication and user synchronization

| ID | Requirement |
|---|---|
| FR-AUTH-01 | Users authenticate with their existing AASTU Gibi Gubae SSO credentials. |
| FR-AUTH-02 | The frontend sends credentials to the FastAPI backend; it must not call SSO directly. |
| FR-AUTH-03 | The backend validates the SSO response and creates or updates the local user. |
| FR-AUTH-04 | The backend creates its own application session after successful SSO sign-in. It must not reuse the SSO token as the application session token. |
| FR-AUTH-05 | The local user stores the stable SSO user ID. |
| FR-AUTH-06 | The local user stores only SSO fields needed by this application. |
| FR-AUTH-07 | The backend records the SSO `role` and `admin` classification and derives `isOverallAdministrator` / `is_overall_administrator` from `admin`. |
| FR-AUTH-08 | The backend supports sign-out by revoking the application session. |
| FR-SYNC-01 | The system synchronizes users during sign-in and through periodic synchronization of the SSO user directory. |
| FR-SYNC-02 | Synchronization creates new users, updates existing SSO fields, updates SSO administrative classification, and revokes Overall Administrator status when SSO revokes it. |
| FR-SYNC-03 | Revoking Overall Administrator status must not delete the user or remove other local permissions. |
| FR-SYNC-04 | A failed or unavailable SSO directory sync must not revoke Overall Administrator privileges. |
| FR-SYNC-05 | Pagination and completeness of the SSO directory endpoint must be verified. `OPEN` |

## 2. Organizational units

| ID | Requirement |
|---|---|
| FR-UNIT-01 | The system stores and lists the 11 organizational units. |
| FR-UNIT-02 | Unit codes are unique. |
| FR-UNIT-03 | Units with business records cannot be hard-deleted. |
| FR-UNIT-04 | SSO department/unit names can be mapped to local units where needed. |

## 3. Authorization and permissions

| ID | Requirement |
|---|---|
| FR-AUTHZ-01 | Every protected endpoint checks authentication, Overall Administrator status, `GLOBAL_ALL`, unit-scoped permissions, and business rules. |
| FR-AUTHZ-02 | Supported permissions: `READ`, `WRITE`, `APPROVE_PLANS`, `APPROVE_REPORTS`, `ASSIGN_PERMISSIONS`, `UNIT_ALL`, `GLOBAL_ALL`. |
| FR-AUTHZ-03 | Unit permissions require a `unit_id`; `GLOBAL_ALL` must have a null `unit_id`. |
| FR-AUTHZ-04 | An Overall Administrator can manage everything across all units and grant or revoke `GLOBAL_ALL`, `UNIT_ALL`, and unit-scoped permissions. |
| FR-AUTHZ-05 | An Overall Administrator is any user whose SSO `admin` value is `sub_admin`, `admin`, or `super_admin` (all receive the same Overall Administrator authority). `CONFIRMED` |
| FR-AUTHZ-06 | `GLOBAL_ALL` is an ordinary locally stored permission bundle usable by a regular user. A `GLOBAL_ALL` holder can read/create/update eligible records, approve/return plans and reports, and assign/revoke unit-scoped permissions across all units, including granting/revoking `UNIT_ALL` and individual unit permissions such as `ASSIGN_PERMISSIONS`. A `GLOBAL_ALL` holder cannot grant or revoke `GLOBAL_ALL` for any user, cannot modify their own permissions, and cannot modify SSO-derived Overall Administrator status. |
| FR-AUTHZ-07 | A `UNIT_ALL` holder has all applicable unit-level capabilities within that unit—`READ`, `WRITE`, `APPROVE_PLANS`, `APPROVE_REPORTS`, and `ASSIGN_PERMISSIONS`—and can manage individual unit-scoped permissions, including `ASSIGN_PERMISSIONS`, within that unit. A `UNIT_ALL` holder cannot grant or revoke `UNIT_ALL` or `GLOBAL_ALL`, cannot manage permissions outside that unit, and cannot modify their own permissions. `CONFIRMED` |
| FR-AUTHZ-08 | A user with `ASSIGN_PERMISSIONS` can manage eligible ordinary unit-scoped permissions within the assigned unit only. Whether they may grant or revoke `ASSIGN_PERMISSIONS` itself is `OPEN`. |
| FR-AUTHZ-09 | No user may modify their own permissions, including an Overall Administrator, `GLOBAL_ALL` holder, or `UNIT_ALL` holder. |
| FR-AUTHZ-10 | The backend is the enforcement point; frontend restrictions are not security controls. |
| FR-AUTHZ-11 | Permission exclusions/DENY rules are excluded from the MVP. |
| FR-AUTHZ-12 | Permission changes are auditable, including who granted or revoked each permission. |
| FR-AUTHZ-13 | Overall Administrator authority, `GLOBAL_ALL`, and `UNIT_ALL` are distinct concepts: Overall Administrator status comes only from SSO, while `GLOBAL_ALL` and `UNIT_ALL` are local permission bundles in `user_permissions`. They must not be represented as interchangeable roles. |
| FR-AUTHZ-14 | Only an SSO-derived Overall Administrator can grant or revoke `GLOBAL_ALL`; `GLOBAL_ALL` is not Overall Administrator status and cannot modify Overall Administrator status. |

## 4. Planning

| ID | Requirement |
|---|---|
| FR-PLAN-01 | Users with appropriate unit permissions can create, list, view, edit, and soft-delete plans. |
| FR-PLAN-02 | Plans belong to one organizational unit and one plan type: `WEEKLY`, `QUARTERLY`, `HALF_YEAR`, `ANNUAL`. |
| FR-PLAN-03 | Weekly plans contain start/end dates and activities. Each activity has completion status, progress notes, and an incomplete reason where applicable. |
| FR-PLAN-04 | An organizational unit cannot have two non-deleted overlapping weekly plan periods or duplicate weekly plans for the same period. |
| FR-PLAN-05 | Unfinished weekly activities can be carried over to a next weekly plan by referencing the immediate predecessor activity. Lineage is preserved. |
| FR-PLAN-06 | Deleting an activity requires a reason; deleting a carried-over activity must not erase historical lineage. |
| FR-PLAN-07 | Quarterly plans use quarter numbers 1–4; half-year plans use half-year numbers 1–2; annual plans have an executive committee and budget amount/source. |
| FR-PLAN-08 | Supported budget sources are `MEMBERS`, `SECRETARIAT`, and `BOTH`. |
| FR-PLAN-09 | Quarterly, half-year, and annual plans require approval; new plans start in `DRAFT` and become `PENDING` on submission. |
| FR-PLAN-10 | Plans can be searched/filtered by organizational unit, year, and type. |
| FR-PLAN-11 | Exact period boundary conventions are `OPEN`. |

## 5. Reporting

| ID | Requirement |
|---|---|
| FR-REP-01 | Users with appropriate unit permissions can create, list, view, edit, and soft-delete quarterly, half-year, and annual reports. |
| FR-REP-02 | Reports are manually prepared and entered; they are not generated automatically from weekly plans. |
| FR-REP-03 | There is no separate weekly report entity. |
| FR-REP-04 | Report items support completed/not-completed activities, reasons, completion percentage, measurement method, indicators, out-of-plan activities, and notes. |
| FR-REP-05 | Reports require approval and use the same status workflow as plans. |
| FR-REP-06 | The exact quarterly, half-year, and annual report templates and required fields are `OPEN`; the schema is provisional until templates are reviewed. |
| FR-REP-07 | Reports can be searched/filtered by organizational unit, year, and type. |

## 6. Approval workflow

| ID | Requirement |
|---|---|
| FR-APP-01 | Plans (quarterly, half-year, annual) and reports require approval. |
| FR-APP-02 | Statuses are `DRAFT`, `PENDING`, `RETURNED_FOR_CORRECTION`, `APPROVED`. |
| FR-APP-03 | `APPROVE_PLANS` and `APPROVE_REPORTS` are independent permissions. |
| FR-APP-04 | A reviewer with the relevant permission may approve or return a submitted record. Returning for revision requires a reason. |
| FR-APP-05 | Authors can resubmit returned records; status returns to `PENDING`. |
| FR-APP-06 | Whether a user may approve their own submission is `OPEN`; safe proposed default is to prohibit self-approval (API-01). |
| FR-APP-07 | All submission, approval, and return events are appended to approval history and never overwritten. |
| FR-APP-08 | Status changes are performed only through dedicated services; ordinary update requests cannot set approval statuses arbitrarily. |

## 7. Editing, deletion, and history

| ID | Requirement |
|---|---|
| FR-HIST-01 | Business records are soft-deleted only. Permanent deletion is not allowed. |
| FR-HIST-02 | Deletion requires a reason and records the deleting user and timestamp. |
| FR-HIST-03 | Ordinary users cannot modify approved records or records whose planning/reporting period has ended. |
| FR-HIST-04 | Administrators can correct approved or expired records with an edit reason. |
| FR-HIST-05 | Meaningful edits create sequential revision snapshots; administrators can inspect detailed revision history. |
| FR-HIST-06 | Ordinary users see an Edited indicator where applicable but not detailed revision history. |
| FR-HIST-07 | Every action other than viewing writes an activity log entry in the same database transaction. |

## 8. User interface support

| ID | Requirement |
|---|---|
| FR-UI-01 | The user interface is Amharic. |
| FR-UI-02 | The interface uses the Ethiopian calendar; the frontend converts dates to Gregorian before sending them to the backend. |
| FR-UI-03 | The backend does not require a separate Ethiopian calendar year field. |
| FR-UI-04 | English UI is excluded from Phase 1. |
