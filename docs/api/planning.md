# Planning API

## Plan types

| Type | Period key | Approval workflow | Notes |
|---|---|---|---|
| `WEEKLY` | Ethiopian year plus Gregorian start/end dates | No formal approval workflow defined | One record combines planned activities and weekly progress. |
| `QUARTERLY` | Ethiopian year + quarter 1–4 | Required | Must be submitted and approved. |
| `HALF_YEAR` | Ethiopian year + half 1–2 | Required | Must be submitted and approved. |
| `ANNUAL` | Ethiopian year | Required | Includes budget amount, funding source, and executive committee. |

`year` is the Ethiopian calendar year used for institutional reporting. `startDate` and `endDate` are Gregorian ISO dates. The frontend performs Ethiopian-to-Gregorian conversion before sending dates. Validate period/date consistency in the application; do not infer that the Gregorian year equals the Ethiopian year.

## Plan lifecycle

Formal plans use:

`DRAFT → PENDING → APPROVED`

or

`DRAFT → PENDING → RETURNED_FOR_CORRECTION → PENDING → ... → APPROVED`

A return requires a reason. Resubmission creates a new history event. Weekly plans do not use these formal approval transitions; their `status` is null in the API response pending a separate weekly publication-state decision.

## Plan constraints

- Only one quarterly/half-year/annual plan may exist for the same unit, Ethiopian year, type, and period number.
- A unit cannot have overlapping weekly plans. Treat the start and end dates as inclusive unless the institution confirms otherwise; enforce overlaps transactionally, preferably with a PostgreSQL range exclusion constraint.
- A weekly plan cannot be submitted to the formal approval endpoints.
- Annual plan creation requires an executive committee, budget amount, and funding source (`MEMBERS`, `SECRETARIAT`, or `BOTH`).
- Executive committee records are listed read-only with required `startDate`/`endDate` and `isActive`; committee maintenance remains `OPEN` (API-14).
- The API returns Gregorian dates; it does not return a formatted Ethiopian date as the canonical persisted date.

## Activities

- Activities belong to a plan.
- An activity has a title, optional description, and optional indicator.
- Weekly progress is recorded via `PUT /activities/{activityId}/result`.
- `COMPLETED` means 100%; `NOT_COMPLETED` means 0%; `PARTIALLY_COMPLETED` requires 1–99%.
- A reason is required when an activity is incomplete; validation must enforce this even where the current OpenAPI schema permits nullable fields for partial updates.
- Carry-over creates a new activity in a later weekly plan of the same unit. `carriedOverFromId` references the immediate predecessor, preserving a chain of carry-over history.
- Soft deletion requires a reason. A deleted carried-over item does not delete its ancestors or descendants.

## Editing and deletion

- Writers may edit eligible draft or returned records while the relevant period is active.
- A pending record is locked from author edits until it is returned.
- Approved records and records in ended periods are immutable to ordinary writers.
- Overall Administrator and `GLOBAL_ALL` holders may correct approved or expired records; a reason is mandatory. This applies to plan/activity edits, weekly results, carry-over into an ended week, and report/report-item edits including additions; meaningful changes create revisions.
- No hard deletion. All deletion operations record a reason and actor.
