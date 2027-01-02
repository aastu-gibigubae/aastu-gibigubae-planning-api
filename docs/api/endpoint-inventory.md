# Endpoint inventory

Base URL: `/api/v1`

All routes require the local session cookie unless explicitly marked public. IDs in path parameters are UUIDs. List endpoints use `page` (default 1) and `pageSize` (default 20, maximum 100) unless otherwise stated.

## Health and authentication

| Method | Path | Purpose | Access |
|---|---|---|---|
| GET | `/health` | Liveness check | Public |
| POST | `/auth/sign-in` | Authenticate through institutional SSO and issue local cookie | Public; rate limited |
| POST | `/auth/sign-out` | Revoke current session | Authenticated |
| GET | `/me` | Current user and stored local permission grants | Authenticated |

## Reference data

| Method | Path | Purpose | Access |
|---|---|---|---|
| GET | `/units` | List configured organizational units | Authenticated |
| GET | `/executive-committees` | List committees selectable on annual plans | Authenticated; record visibility rules apply to use |

## Users and permissions

| Method | Path | Purpose | Access |
|---|---|---|---|
| GET | `/users` | Search synchronized SSO users | Overall Administrator / GLOBAL_ALL globally; otherwise permission-management scope required |
| GET | `/users/{userId}` | Read user details | Overall Administrator / GLOBAL_ALL or relevant permission manager |
| GET | `/users/{userId}/permissions` | Read active grants | Only within caller's management scope, except global administrators |
| POST | `/users/{userId}/permissions` | Grant one permission | Grant hierarchy applies; self-targeting prohibited |
| DELETE | `/users/{userId}/permissions/{permissionId}` | Revoke one permission | Grant hierarchy applies; self-targeting prohibited |
| POST | `/admin/sso-sync` | Manually synchronize SSO directory | Overall Administrator or GLOBAL_ALL; see open decision on exact operational access |

## Plans and activities

| Method | Path | Purpose | Access |
|---|---|---|---|
| GET | `/plans` | List plans with filters | READ in each returned unit |
| POST | `/plans` | Create weekly or periodic plan | WRITE in target unit |
| GET | `/plans/{planId}` | Read plan and activities | READ in plan unit |
| PATCH | `/plans/{planId}` | Update editable plan fields | WRITE, subject to workflow/period rules |
| POST | `/plans/{planId}/deletion` | Soft-delete plan with reason | WRITE for eligible records; Overall Administrator / GLOBAL_ALL for approved or expired records |
| POST | `/plans/{planId}/submit` | Submit or resubmit a non-weekly plan | WRITE in plan unit |
| POST | `/plans/{planId}/decision` | Approve or return plan | APPROVE_PLANS in plan unit or broader bundle |
| GET | `/plans/{planId}/approval-history` | Read approval history | READ in plan unit |
| GET | `/plans/{planId}/activities` | List activities | READ in plan unit |
| POST | `/plans/{planId}/activities` | Add activity | WRITE in plan unit |
| GET | `/activities/{activityId}` | Read activity | READ in parent plan unit |
| PATCH | `/activities/{activityId}` | Edit activity description/indicator | WRITE, subject to parent-plan rules |
| POST | `/activities/{activityId}/deletion` | Soft-delete activity with reason | WRITE, subject to parent-plan rules |
| PUT | `/activities/{activityId}/result` | Record weekly activity progress | WRITE; weekly plans only |
| POST | `/activities/{activityId}/carry-over` | Copy unfinished activity to a later week | WRITE in the same unit; target must be a later weekly plan |

## Reports and report items

| Method | Path | Purpose | Access |
|---|---|---|---|
| GET | `/reports` | List manually entered reports | READ in each returned unit |
| POST | `/reports` | Create quarterly, half-year, or annual report | WRITE in target unit |
| GET | `/reports/{reportId}` | Read report and items | READ in report unit |
| PATCH | `/reports/{reportId}` | Update editable report | WRITE, subject to workflow/period rules |
| POST | `/reports/{reportId}/deletion` | Soft-delete report with reason | WRITE for eligible records; Overall Administrator / GLOBAL_ALL for approved or expired records |
| POST | `/reports/{reportId}/submit` | Submit or resubmit report | WRITE in report unit |
| POST | `/reports/{reportId}/decision` | Approve or return report | APPROVE_REPORTS in report unit or broader bundle |
| GET | `/reports/{reportId}/approval-history` | Read report approval history | READ in report unit |
| GET | `/reports/{reportId}/items` | List report items | READ in report unit |
| POST | `/reports/{reportId}/items` | Add report item | WRITE in report unit |
| GET | `/report-items/{itemId}` | Read report item | READ in parent report unit |
| PATCH | `/report-items/{itemId}` | Edit report item | WRITE, subject to parent-report rules |
| POST | `/report-items/{itemId}/deletion` | Soft-delete report item with reason | WRITE, subject to parent-report rules |

## Approval inbox, audit, and revisions

| Method | Path | Purpose | Access |
|---|---|---|---|
| GET | `/approvals` | List pending plan/report approvals | Relevant APPROVE_PLANS or APPROVE_REPORTS scope |
| GET | `/logs` | Search system activity logs | Overall Administrator / GLOBAL_ALL initially |
| GET | `/logs/{logId}` | Read one activity log entry | Same as `/logs` |
| GET | `/revisions` | Read before/after record revisions | Overall Administrator / GLOBAL_ALL initially |

## Deliberately not exposed as API endpoints

- The daily SSO synchronization job is an internal scheduled task; it is not an HTTP endpoint.
- Overall Administrator status is never granted or revoked through the application API. It is derived from SSO.
- Hard deletion is not supported.
- Permission exclusions/deny rules are not part of the MVP.
- Unit and committee maintenance endpoints are not included until their administrative ownership is decided.
