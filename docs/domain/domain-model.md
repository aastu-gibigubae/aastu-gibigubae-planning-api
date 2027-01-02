# Domain Model

**Status:** `CONFIRMED` for the entities and concepts below; field-level details are in [`../database/database-design.md`](../database/database-design.md).

## 1. Core concepts

### User

A local representation of an SSO identity. A user has:

- A stable SSO identifier and locally synchronized name, phone, and department information.
- An SSO `admin` classification with a derived boolean `is_admin`; SSO `role` is ignored and not stored.
- No application role; capabilities beyond administrator status come from explicit permissions.
- No implicit access to organizational units.
- Explicit permissions in zero, one, or many units.
- One or more application sessions.

Users are never hard-deleted because historical records reference them.

### Organizational unit

One of 11 units: 10 departments plus the Gibi Gubae Secretariat office. Every plan, report, and unit-scoped permission belongs to a unit.

### Permission

An explicit grant that lets a user act within a unit or across the application. There are no deny rules in the MVP. The three authority concepts are distinct and must not be treated as interchangeable roles:

1. **Overall Administrator** — derived from a non-null SSO `admin` value; never stored as a local permission and never locally grantable.
2. **`GLOBAL_ALL`** — an ordinary locally stored permission bundle; it provides almost all application capabilities, except it never permits granting or revoking `GLOBAL_ALL` itself.
3. **`UNIT_ALL`** — a locally stored permission bundle providing all applicable capabilities within one organizational unit, including `ASSIGN_PERMISSIONS`.

Individual permission values:

- `READ`, `WRITE`, `APPROVE_PLANS`, `APPROVE_REPORTS`, `ASSIGN_PERMISSIONS` are unit-scoped.
- `UNIT_ALL` is a unit-scoped bundle including `READ`, `WRITE`, `APPROVE_PLANS`, `APPROVE_REPORTS`, and `ASSIGN_PERMISSIONS`.
- `GLOBAL_ALL` is an application-wide bundle with no `unit_id`; it provides all individual unit capabilities across all units plus management of unit-scoped permissions and `UNIT_ALL`, except grant/revoke of `GLOBAL_ALL`.

### Plan

An organizational planning record of one type:

- `WEEKLY` — combines plan and progress; contains activities; supports carry-over.
- `QUARTERLY` — quarter number 1–4; requires approval.
- `HALF_YEAR` — half-year number 1–2; requires approval.
- `ANNUAL` — associated with an executive committee and budget; requires approval.

### Plan item (activity)

An individual activity inside a plan. For weekly plans it records completion status, progress notes, and incomplete reasons. A carried-over activity references its immediate predecessor via `carried_over_from_id`, preserving lineage across weeks.

### Executive committee

An organizational entity associated with annual plans. It is not necessarily a user account. One committee may be associated with annual plans across units.

### Report

A manually prepared periodic record (`QUARTERLY`, `HALF_YEAR`, `ANNUAL`) belonging to a unit. Reports are separate from plans and are never generated automatically from weekly progress.

### Report item

An activity or measurement inside a report, supporting completion status, percentage, incomplete reason, measurement method, out-of-plan flag, and notes. Exact report templates remain `OPEN`.

### Approval

A workflow applied to periodic plans and reports with statuses `DRAFT`, `PENDING`, `RETURNED_FOR_CORRECTION`, and `APPROVED`. Each submission, approval, and return-for-correction event is preserved in `approval_history`.

### Session

An application-managed login session created after SSO authentication. It is distinct from the SSO token and is identified by a cryptographically random opaque token whose hash is stored.

### Audit and historical records

- **Activity log** — who performed which non-viewing action, on what record/unit, and when.
- **Deletion record** — reason, actor, and timestamp for a soft deletion.
- **Record revision** — snapshot of a meaningful edit, with editor, revision number, reason, and timestamp.

## 2. Aggregates and ownership

- A **plan** owns its activities. Activities are managed through plan-scoped workflows.
- A **report** owns its report items.
- A **user** owns sessions and permission assignments (granted by another user), but historical records remain valid even if the user becomes inactive.
- An **organizational unit** owns plans, reports, and unit-scoped permissions.
- An **approval or audit event** references a target record polymorphically through `record_type` + `record_id`; application validation must verify the target.

## 3. Permission model summary

| Actor | Unit access | Grant/revoke ordinary unit permissions | Grant/revoke `UNIT_ALL` | Grant/revoke `GLOBAL_ALL` |
|---|---|---|---|---|
| Overall Administrator (SSO) | All units | Yes | Yes | Yes |
| `GLOBAL_ALL` holder | All units | Yes, including `ASSIGN_PERMISSIONS` | Yes | **No** |
| `UNIT_ALL` holder | Its unit | Yes, within its unit, including `ASSIGN_PERMISSIONS` | **No** | **No** |
| `ASSIGN_PERMISSIONS` holder | Its unit | Yes, within its unit (whether they can grant/revoke `ASSIGN_PERMISSIONS` itself is `OPEN`) | **No** | **No** |
| Regular user | None by default | No | No | No |

No user can modify their own permissions, including any Overall Administrator or bundle holder. `GLOBAL_ALL` is not Overall Administrator status and cannot change Overall Administrator status. See [`../architecture/authentication-and-authorization.md`](../architecture/authentication-and-authorization.md).

## 4. Lifecycle overview

1. A user signs in through SSO; the local user and application session are created/updated.
2. Authorized users create plans and reports in `DRAFT`.
3. They submit records, moving them to `PENDING`.
4. An authorized reviewer approves or returns for correction (`RETURNED_FOR_CORRECTION` with reason).
5. Authors revise and resubmit; approval history keeps every event.
6. Unfinished weekly activities can be carried forward; old records remain intact.
7. Approved/expired records are read-only to ordinary users; administrators may correct with a reason.
8. Deletion is always soft and requires a reason; revisions and audit events preserve accountability.
