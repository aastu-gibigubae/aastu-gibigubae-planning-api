# Reporting Rules

**Status:** Core rules `CONFIRMED`; detailed report templates and fields `OPEN`. See the proposed API-guide template in [`report-template-proposal.md`](report-template-proposal.md) and [`../api/reporting.md`](../api/reporting.md).

## 1. Report types

- `QUARTERLY`
- `HALF_YEAR`
- `ANNUAL`

Each report belongs to one organizational unit. There is no weekly report entity: weekly progress is recorded inside weekly plans.

## 2. Manual preparation

- Reports are manually prepared and entered into the system.
- Reports are **not** automatically generated from weekly plans or weekly progress.
- Reports must not be automatically approved based on weekly records.
- A report's approved status comes only from the approval workflow.

## 3. Report content requirements

The report structure must support:

- Completed activities.
- Activities that were not completed.
- Planned activities that remain unfinished.
- Reasons for incomplete activities.
- Indicators and measurement methods.
- Completion percentages.
- Activities performed outside the original plan (`is_out_of_plan`).

## 4. Provisional report item structure

The `report_items` table currently supports:

| Field | Purpose |
|---|---|
| `title` | Activity description |
| `description` | Optional details |
| `completion_status` | Completion status |
| `completion_percentage` | Numeric percentage, validated within range |
| `incomplete_reason` | Reason when not completed |
| `measurement_method` | How completion/indicator was measured |
| `is_out_of_plan` | Marks activities outside the original plan |
| `notes` | Optional notes |

**Provisional:** These fields are a starting logical structure. Do not treat them as the final report form or invent required fields/calculations before the actual institutional templates are reviewed.

## 5. Completion and indicator rules

- Completion percentage must be validated within `0`–`100`.
- The exact calculation rules, indicator definitions, and aggregation rules for each report type are `OPEN` until templates are reviewed.
- Weekly progress calculation lives in `src/app/services/progress.py` and is documented as the SRS 4.11 proposed method; do not assume it applies unchanged to periodic reports.

## 6. Approval and editing

- Reports use the same status workflow as plans: `DRAFT → PENDING → APPROVED`, with `RETURNED_FOR_CORRECTION` when returned.
- Approving a report requires `APPROVE_REPORTS` in the unit; approving a plan requires `APPROVE_PLANS`.
- Report status changes are made only through dedicated services.
- Soft deletion and edit restrictions follow the shared rules in [`planning-rules.md`](planning-rules.md) and [`../database/data-integrity.md`](../database/data-integrity.md).
- Meaningful edits create record revisions; approved/expired reports are read-only to ordinary users and editable by administrators with a reason.

## 7. Open items

| Item | Status |
|---|---|
| Quarterly report template fields and layout | `OPEN` |
| Half-year report template fields and layout | `OPEN` |
| Annual report template fields and layout | `OPEN` |
| Exact completion percentage / indicator calculations | `OPEN` |
| Period boundary conventions for reports | `OPEN` |
| Whether report items relate explicitly to plan items | `OPEN` — no requirement currently defines a database link |
