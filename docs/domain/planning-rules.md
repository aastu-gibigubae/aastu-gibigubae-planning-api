# Planning Rules

**Status:** `CONFIRMED` unless marked `OPEN`.

## 1. Plan types

All plans are stored in one `plans` table with `plan_type`:

- `WEEKLY`
- `QUARTERLY`
- `HALF_YEAR`
- `ANNUAL`

Every plan belongs to exactly one organizational unit.

## 2. Weekly plans

A weekly plan combines planning and progress reporting into one record.

Required/expected fields:

- `start_date`, `end_date` (Gregorian dates stored by the backend).
- One or more activities (`plan_items`).
- Each activity's completion status, short progress notes, and an incomplete reason when not completed.

Rules:

1. An organizational unit cannot have two overlapping weekly planning periods among non-deleted records.
2. An organizational unit cannot create duplicate weekly plans for the same period.
3. The overlap restriction applies only to non-deleted records.
4. Users need appropriate `WRITE` authorization in the unit to manage weekly plans and activities.
5. Deleting an activity requires a reason.
6. Unfinished activities can be carried into a following weekly plan.
7. A carried-over activity references its immediate predecessor via `carried_over_from_id`, not the original record. This preserves lineage across multiple weeks.
8. Deleting a carried-over activity must not erase its historical lineage or previous versions.
9. A PostgreSQL date-range exclusion constraint is the preferred way to enforce non-overlap.
10. Exact weekly start/end day conventions are `OPEN`.

## 3. Quarterly plans

- Belong to one unit and one year.
- Have quarter number `1`–`4` in `period_number`.
- Require approval and start in `DRAFT`, becoming `PENDING` on submission.
- Period boundary conventions are `OPEN`.

## 4. Half-year plans

- Belong to one unit and one year.
- Have half-year number `1` or `2` in `period_number`.
- Require approval and start in `DRAFT`.
- Period boundary conventions are `OPEN`.

## 5. Annual plans

- Belong to one unit and one year.
- Require an associated executive committee (`executive_committee_id`).
- Include a budget amount and funding source.
- Require approval.
- Budget fields apply only to annual plans.

### Budget

| Field | Rule |
|---|---|
| `budget_amount` | Numeric, non-negative; applicable to annual plans only. Exact precision/sign constraints to be finalized in implementation. |
| `funding_source` | One of `MEMBERS`, `SECRETARIAT`, `BOTH` (API field `fundingSource`). |

## 6. Period number validation

| Plan type | `period_number` |
|---|---|
| `WEEKLY` | Must be null |
| `QUARTERLY` | 1–4 |
| `HALF_YEAR` | 1–2 |
| `ANNUAL` | Must be null |

The database and/or service layer must reject invalid combinations.

## 7. Plan editing and deletion

- Draft/revision-required plans may be edited by users with `WRITE` in the unit within permitted periods.
- Ordinary users cannot modify approved plans or plans whose period has ended.
- Administrators may correct approved or expired plans with an edit reason; the edit creates a revision.
- Soft deletion requires a reason; ordinary users may delete eligible non-approved records within the permitted period, and administrators may also soft-delete approved records.
- Soft-deleted plans are excluded from normal queries.
- Status changes go through the approval workflow service, never through ordinary plan updates.

See [`../database/data-integrity.md`](../database/data-integrity.md) and [`approval-workflow.md`](approval-workflow.md).
