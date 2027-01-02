# Reporting API

## Report types

The API supports manually entered `QUARTERLY`, `HALF_YEAR`, and `ANNUAL` reports. Weekly progress remains on the weekly plan/activity records. Periodic reports are not automatically generated from weekly progress.

## Initial report structure (provisional)

A report contains:

1. Unit, Ethiopian reporting year, report type, period number where applicable, and Gregorian start/end dates.
2. An optional executive summary.
3. A completion assessment containing the overall percentage not completed and a textual explanation of the measurement method.
4. Report items classified as `PLANNED_ACTIVITY`, `UNPLANNED_ACTIVITY`, or `INDICATOR`.
5. For each item: title, optional description, outcome status, completion percentage, reason for incomplete work, indicator, and measurement method.

This is a suggested data structure, not an approved institutional template. It must be compared with the actual quarterly, half-year, and annual report forms before the contract is frozen. See `../domain/report-template-proposal.md`.

## Report lifecycle

Reports use the same formal workflow as non-weekly plans:

`DRAFT → PENDING → APPROVED`

or

`DRAFT → PENDING → RETURNED_FOR_CORRECTION → PENDING → ... → APPROVED`

A returned report must include a reason. The author edits and resubmits it. Every submission and decision is preserved in approval history.

## Validation

- Quarterly period number is 1–4.
- Half-year period number is 1–2.
- Annual period number is null.
- `COMPLETED` items must represent 100%; `NOT_COMPLETED` items 0%; `PARTIALLY_COMPLETED` items 1–99%.
- An incomplete or partially completed item requires a reason.
- Percentages use decimal values, not binary floating-point storage in the database.
- The overall not-completed percentage formula, denominator, rounding, and whether the value is manually entered or server-calculated remain open pending institutional template review.
