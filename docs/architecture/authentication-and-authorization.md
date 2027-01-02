# Authentication and Authorization

**Status:** Architecture `CONFIRMED`; session transport frontend integration `OPEN`; whether a user holding only `ASSIGN_PERMISSIONS` may grant/revoke `ASSIGN_PERMISSIONS` itself is `OPEN`.

## 1. Authentication through SSO

### 1.1 Provider

- Base URL: `https://aastugibigubae-sso.onrender.com` (configured via `SSO_BASE_URL`).
- `POST /api/v1/auth/sign-in` — authenticate users.
- `GET /api/v1/users` — user directory.

### 1.2 Sign-in flow

1. User enters SSO credentials in the frontend.
2. Frontend sends credentials to the FastAPI backend.
3. Backend calls SSO.
4. SSO validates credentials and returns identity and administrative information.
5. Backend validates the response and creates or updates the local user.
6. Backend creates an application session.
7. Frontend uses application session credentials for subsequent requests.

Rules:

- The frontend must not communicate directly with SSO using the user's password.
- The application must not reuse the SSO access token as its own session token.
- Store only SSO fields needed by this application.
- SSO passwords and tokens must never be logged.
- The local user stores the stable SSO user ID to recognize the user across sign-ins.

### 1.3 SSO user fields

Observed response fields include `id`, `first_name`, `father_name`, `grandfather_name`, `phone_number`, `student_id`, `department`, `role`, `admin`, `groups`, and `registration_status`.

Local `users` storage keeps only relevant fields (see [`../database/database-design.md`](../database/database-design.md)). The SSO response schema still needs final confirmation in implementation.

### 1.4 SSO administrative classification

SSO returns two separate fields: `role` and `admin`.

**Confirmed mapping:**

- If `admin` is `sub_admin`, `admin`, or `super_admin`, the user receives the application's **Overall Administrator** authority (`is_overall_administrator = true`).
- All three values grant the **same** authority; there are no separate application levels for them.
- Any other/null value means the user is not an Overall Administrator.
- Do not derive Overall Administrator status from the ordinary `role` field (`member` / `student`).
- The application must not create independent Overall Administrator accounts.

The SSO service is the source of truth. Synchronization updates `sso_admin_level` and `is_overall_administrator`; when SSO revokes administrative classification, the local user loses Overall Administrator authority while retaining other local permissions and historical records. Unknown future `admin` values fail closed as non-administrator and retain the raw value for diagnostics.

## 2. Application sessions

- After SSO sign-in, the backend creates a row in `user_sessions` and issues an opaque, cryptographically random session token.
- Only `token_hash` is stored in the database; raw tokens are never stored.
- Sessions have an expiry (`expires_at`), can be revoked (`revoked_at`), and track `last_used_at`.
- Logout revokes the session.
- Protected requests validate the application session and load the user/permissions.
- Current backend transport decision: HttpOnly cookie `gibigubae_session`; final frontend session transport confirmation remains `OPEN`. See [`../decisions/ADR-002-session-management.md`](../decisions/ADR-002-session-management.md).
- Cookies require CSRF protection for state-changing requests when applicable. The current safe default validates `Origin`/`Referer` on unsafe methods against the configured `WEB_ORIGIN` and API origin, in addition to the `SameSite` cookie attribute; the final production topology and mechanism remain `OPEN` (API-07).

## 3. Authorization model

Authorization has two scopes: **global** and **organizational-unit**. Overall Administrator authority comes only from SSO; all other authority comes from explicit local permission grants/bundles.

The model distinguishes three concepts that must never be treated as interchangeable roles:

1. **Overall Administrator** — derived from the SSO `admin` classification; not locally grantable.
2. **`GLOBAL_ALL`** — an ordinary locally stored permission bundle providing almost all application capabilities; it never includes the ability to grant or revoke `GLOBAL_ALL`.
3. **`UNIT_ALL`** — a locally stored permission bundle providing all applicable capabilities within one organizational unit, including `ASSIGN_PERMISSIONS`.

### 3.1 User categories

#### Overall Administrator (SSO)

- Identified by synchronized SSO `admin` classification: `sub_admin`, `admin`, or `super_admin`.
- Highest authority; can access all units, manage users/permissions, grant and revoke `GLOBAL_ALL`, `UNIT_ALL`, and unit-scoped permissions, and perform administrative operations.
- Cannot be created or revoked locally; status changes only through SSO synchronization.
- Cannot modify their own local permissions.

#### Regular user

- Authenticated user without Overall Administrator authority.
- Receives access only through explicit local permissions or bundles.
- Does not automatically access their own organizational unit.

#### `GLOBAL_ALL` holder

- An ordinary application permission bundle granted by an Overall Administrator to another user. It is not an Overall Administrator status and does not change SSO classification.
- Can read records across all organizational units.
- Can create and update eligible records across all organizational units.
- Can approve and return plans across all organizational units.
- Can approve and return reports across all organizational units.
- Can assign and revoke unit-scoped permissions across all organizational units.
- Can grant and revoke `UNIT_ALL` across all organizational units.
- Can grant and revoke individual unit-scoped permissions, including `ASSIGN_PERMISSIONS`, across all organizational units.
- **Cannot grant or revoke `GLOBAL_ALL` for any user.**
- Cannot modify their own permissions.
- Cannot modify Overall Administrator status.

#### `UNIT_ALL` holder

- An ordinary application permission bundle granted by an Overall Administrator or a `GLOBAL_ALL` holder for one unit.
- Includes every applicable unit-level permission within that unit: `READ`, `WRITE`, `APPROVE_PLANS`, `APPROVE_REPORTS`, and `ASSIGN_PERMISSIONS`.
- Can therefore manage individual unit-scoped permissions, including `ASSIGN_PERMISSIONS`, within that unit, subject to the restriction against modifying their own permissions.
- Cannot grant or revoke `UNIT_ALL` or `GLOBAL_ALL`.
- Cannot manage permissions outside the assigned unit or modify their own permissions.

### 3.2 Permission values

| Permission | Scope | Description |
|---|---|---|
| `READ` | Unit (`unit_id` required) | View records within the unit |
| `WRITE` | Unit | Create/update permitted records within the unit |
| `APPROVE_PLANS` | Unit | Approve and return submitted plans |
| `APPROVE_REPORTS` | Unit | Approve and return submitted reports |
| `ASSIGN_PERMISSIONS` | Unit | Manage eligible unit-scoped permissions within the unit |
| `UNIT_ALL` | Unit (`unit_id` required) | Bundle of `READ`, `WRITE`, `APPROVE_PLANS`, `APPROVE_REPORTS`, `ASSIGN_PERMISSIONS` within one unit |
| `GLOBAL_ALL` | Application (`unit_id` null) | Ordinary bundle providing all application capabilities across all units except grant/revoke of `GLOBAL_ALL` |

`APPROVE_PLANS` and `APPROVE_REPORTS` are independent. There are no DENY/exclusion permissions in the MVP. `GLOBAL_ALL` is not an Overall Administrator role; it is stored in `user_permissions` like other local permissions.

### 3.3 Permission grant/revoke authority

Revoke authority follows the same scope rules as grant authority.

| Actor | Grant/revoke ordinary unit permissions | Grant/revoke `UNIT_ALL` | Grant/revoke `GLOBAL_ALL` |
|---|---:|---:|---:|
| Overall Administrator (SSO) | Yes | Yes | Yes |
| `GLOBAL_ALL` holder | Yes, including `ASSIGN_PERMISSIONS` | Yes | **No** |
| `UNIT_ALL` holder | Yes, within unit (includes `ASSIGN_PERMISSIONS`) | **No** | **No** |
| `ASSIGN_PERMISSIONS` holder | Yes, within unit (whether `ASSIGN_PERMISSIONS` itself is included is `OPEN`) | **No** | **No** |
| Regular user | No | No | No |

Additional rules:

- A user must never modify their own permissions, regardless of authority.
- A user cannot grant or revoke permissions above their authority.
- Only an SSO-derived Overall Administrator can grant or revoke `GLOBAL_ALL`.
- `GLOBAL_ALL` can grant/revoke `UNIT_ALL` and individual unit permissions including `ASSIGN_PERMISSIONS`, but cannot grant or revoke `GLOBAL_ALL`.
- `UNIT_ALL` cannot grant or revoke `UNIT_ALL` or `GLOBAL_ALL`.
- No local permission operation can change Overall Administrator status.
- Every local grant records `granted_by`; revocation records `revoked_at`/`revoked_by` and preserves history instead of deleting the grant row.
- Permission changes are audited.
- `ASSIGN_PERMISSIONS` holders: whether they may grant/revoke `ASSIGN_PERMISSIONS` itself to another user is `OPEN`.
- `UNIT_ALL` includes `ASSIGN_PERMISSIONS` within the unit (`CONFIRMED`).

### 3.4 Effective permission interpretation

- Overall Administrator: overall authority across all units, derived from SSO.
- `GLOBAL_ALL`: almost all application capabilities across all 11 units (read, write, approve plans/reports, manage unit permissions, grant/revoke `UNIT_ALL` and individual unit permissions including `ASSIGN_PERMISSIONS`), except grant/revoke `GLOBAL_ALL`.
- `UNIT_ALL`: all applicable unit capabilities within the specified unit, including permission assignment.
- Individual unit permissions: only their specified capabilities in their unit.
- Unit permissions grant nothing in other units.

### 3.5 Enforcement

Every protected endpoint must verify, centrally:

1. Authenticated identity/session.
2. Whether the user is an SSO-derived Overall Administrator.
3. Whether the user has the `GLOBAL_ALL` permission bundle (with its restriction against managing `GLOBAL_ALL`).
4. Whether the user has the required permission/bundle in the target unit.
5. Whether the operation is allowed by business rules (editing periods, approval transitions, self-modification, grant/revoke authority, etc.).

Implement through centralized services or reusable dependencies, not repeated per-endpoint logic.

## 4. User synchronization

Events:

- On successful sign-in.
- Periodically (proposed hourly) from the SSO directory.

Must:

- Create unknown users.
- Update existing SSO fields.
- Update SSO administrative classification.
- Remove Overall Administrator privilege when SSO revokes it.
- Preserve other local permissions and all historical records.

Safety:

- A failed synchronization must not revoke Overall Administrator privileges simply because SSO is unavailable.
- Directory pagination/completeness must be verified (`OPEN`).

## 5. Related documents

- [`../database/database-design.md`](../database/database-design.md)
- [`../database/data-integrity.md`](../database/data-integrity.md)
- [`../decisions/ADR-002-session-management.md`](../decisions/ADR-002-session-management.md)
- [`../decisions/ADR-003-permission-model.md`](../decisions/ADR-003-permission-model.md)
