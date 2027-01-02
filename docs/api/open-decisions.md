# Open API and policy decisions

The following items are deliberately not presented as confirmed requirements. Resolve them with the institution/team before freezing the contract or implementing dependent behavior.

| ID | Decision | Current safe proposal |
|---|---|---|
| API-01 | May a user approve their own plan/report? | Prohibit self-approval until explicitly approved otherwise. |
| API-02 | Can a standalone `ASSIGN_PERMISSIONS` holder grant that permission to another user or grant `UNIT_ALL`? | No. They can grant/revoke only READ, WRITE, APPROVE_PLANS, and APPROVE_REPORTS. `UNIT_ALL` and `GLOBAL_ALL` holders have broader grant authority in their scopes. |
| API-03 | Can a `UNIT_ALL` holder grant `UNIT_ALL` to another user in the same unit? | Resolved: no. The confirmed authorization model prohibits `UNIT_ALL` holders from granting or revoking `UNIT_ALL` or `GLOBAL_ALL`, even within their own unit. |
| API-04 | What are exact SSO directory pagination, authentication, and completeness guarantees? | Verify before relying on GET /api/v1/users for complete daily synchronization. |
| API-05 | What happens if SSO adds a new admin classification? | Resolved: any non-null SSO `admin` value grants Overall Administrator; null or missing means not an administrator. The raw SSO `admin` value is not stored or returned. |
| API-06 | Local session lifetime and idle timeout? | Configure locally; do not assume they equal SSO token expiry. |
| API-07 | Cookie SameSite, domain, CSRF approach, and production frontend/API topology? | Set based on deployment; secure cookie and credentialed CORS required. Current safe default: configurable SameSite, explicit credentialed CORS origin, and `Origin`/`Referer` validation on unsafe methods. |
| API-08 | Is Ethiopian year stored explicitly alongside Gregorian dates? | The API carries Ethiopian `year` separately from Gregorian `startDate`/`endDate`. Confirm date-period conversion rules. |
| API-09 | Are weekly date ranges inclusive? | Treat as inclusive; confirm. |
| API-10 | Weekly plan publication/status beyond no formal approval? | Weekly `status` is null for now; do not invent a weekly approval workflow. |
| API-11 | Actual quarterly, half-year, and annual report templates? | Use the proposed template, then compare with actual documents before finalizing. |
| API-12 | Formula/denominator/rounding for overall not-completed percentage? | Initially supplied manually with measurementMethod; decide if it should be calculated. |
| API-13 | Should a report reference its corresponding plan? | Not included yet; confirm whether the relationship is required and whether one report can reference multiple plans. |
| API-14 | Who creates/updates executive committee records and organizational units? | Read-only listing in this API version; define administrative ownership separately. |
| API-15 | Exact meaning of “period ended” and timezone boundary? | Use institution-approved period dates; persist timestamps in UTC. |
| API-16 | Should GLOBAL_ALL users be allowed to trigger manual SSO sync? | Included provisionally as a broad operational capability; confirm if SSO sync should be reserved to Overall Administrator. |
| API-17 | Who may view audit logs and detailed revisions? | Overall Administrator and GLOBAL_ALL initially; confirm whether unit-scoped administrators need scoped audit visibility. |

Do not quietly remove this list. When a decision is settled, update the relevant guide and `openapi.yaml`, then move the item to a decision record or mark it resolved with the decision date.
