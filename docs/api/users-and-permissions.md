# Users and permissions API

## User identity

- `users.id` is the application's UUID primary key.
- `users.sso_user_id` is the stable identifier supplied by SSO and is unique.
- The local user stores the boolean `is_admin` (API `isAdmin`), derived from the SSO `admin` classification. SSO `role` is ignored and not stored.
- Local user profile synchronization does not create, remove, or overwrite local permission grants.
- There is no application role field; capabilities beyond SSO-derived `isAdmin` come from local permissions.

## Three distinct authorization concepts

### Overall Administrator

- Derived from SSO, not assigned through this application.
- Any non-null SSO `admin` value maps to the same application-level Overall Administrator authority; null or missing means not an administrator.
- Exposed as `isAdmin`; not locally editable.
- May grant or revoke any local permission, including `GLOBAL_ALL`.
- Its authority is refreshed at login and through daily/manual SSO synchronization.

### `GLOBAL_ALL`

- A local permission bundle, not an SSO role and not Overall Administrator status.
- Grants all applicable application capabilities across all organizational units.
- Can grant and revoke unit-scoped permission codes across units, including `UNIT_ALL` and `ASSIGN_PERMISSIONS`.
- Cannot grant or revoke `GLOBAL_ALL`.

### `UNIT_ALL`

- A local permission bundle attached to exactly one organizational unit.
- Includes `READ`, `WRITE`, `APPROVE_PLANS`, `APPROVE_REPORTS`, and `ASSIGN_PERMISSIONS` for that unit.
- Permission management is limited to that same unit.
- It cannot grant or revoke `UNIT_ALL` or `GLOBAL_ALL`, or permissions in another unit.

## Individual permission codes

- `READ`: view records in the assigned unit.
- `WRITE`: create and update eligible records in the assigned unit, subject to workflow and period restrictions.
- `APPROVE_PLANS`: approve or return plans in the assigned unit.
- `APPROVE_REPORTS`: approve or return reports in the assigned unit.
- `ASSIGN_PERMISSIONS`: manage eligible individual permissions in the assigned unit.
- `UNIT_ALL`: bundle of all applicable permissions in one unit, including permission management.
- `GLOBAL_ALL`: bundle of all applicable application permissions across units, except managing `GLOBAL_ALL` itself.

## Grant and revoke rules

| Actor | May grant/revoke | May not grant/revoke |
|---|---|---|
| Overall Administrator | All local codes, including `GLOBAL_ALL` | Their own local grants (self-modification is prohibited) |
| `GLOBAL_ALL` holder | Any unit-scoped code across all units, including `UNIT_ALL` | `GLOBAL_ALL`; own grants |
| `UNIT_ALL` holder | Individual unit-scoped codes within its unit only | `UNIT_ALL`, `GLOBAL_ALL`; any other unit; own grants |
| Standalone `ASSIGN_PERMISSIONS` holder | `READ`, `WRITE`, `APPROVE_PLANS`, `APPROVE_REPORTS` within the granted unit | `ASSIGN_PERMISSIONS`, `UNIT_ALL`, `GLOBAL_ALL`; other units; own grants |

The standalone `ASSIGN_PERMISSIONS` boundary is a conservative anti-escalation rule and should be confirmed before implementation. The API rejects self-grant and self-revoke attempts regardless of the actor's authority.

## Permission scope representation

- `GLOBAL_ALL` must have global scope and `unitId = null`.
- All other codes must have unit scope and a non-null `unitId`.
- A user can hold unit-level permissions in multiple units.
- Enforce uniqueness for active `(user, permission code, scope)` grants, with `unitId` included for unit-scoped grants.
- Revoke by recording a revocation timestamp/actor; preserve grant history.
- No permission exclusion or explicit deny records exist in the MVP.

## API behavior

- `GET /users` is not an unrestricted directory endpoint. The caller must have permission-management authority for the requested scope. Supplying `unitId` limits returned `permissionGrants` to that unit and confirms the caller's authority there; it still allows finding candidate users who do not yet have a grant in that unit so a first grant can be made. Without `unitId`, only the Overall Administrator or a `GLOBAL_ALL` holder may search across the directory.
- `GET /users/{userId}` requires permission-management authority and returns only grants within the caller's manageable unit scope unless the caller is an Overall Administrator or `GLOBAL_ALL` holder.
- `POST /users/{userId}/permissions` grants one permission at a time; it does not replace the user's entire permission set.
- `DELETE /users/{userId}/permissions/{permissionId}` revokes one grant without erasing history.
- The backend is authoritative. Hiding controls in the frontend is not an authorization mechanism.
- Permission changes and audit events must be committed in the same database transaction.
