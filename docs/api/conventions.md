# API conventions

## Base URL and media type
- Base path: `/api/v1`.
- Request and response bodies use `application/json`.
- OpenAPI version: 3.1.0.

## Identifiers
- Internal IDs are UUID strings.
- SSO user identifiers remain opaque strings supplied by SSO.
- Do not use integer IDs in path parameters or foreign-key representations in API payloads.

## Dates and timestamps
- `year` is an Ethiopian calendar year where used for institutional planning/reporting.
- `startDate` and `endDate` are Gregorian dates formatted `YYYY-MM-DD`.
- Timestamps are RFC 3339 date-time values in UTC.
- Date intervals for weekly plans are currently treated as inclusive; confirm this rule with the institution.

## Pagination
List endpoints use `page` (one-based, default 1) and `pageSize` (default 20, maximum 100). Paginated responses contain `items`, `page`, `pageSize`, and `total`.

## HTTP status codes
| Status | Meaning |
|---|---|
| 200 | Successful read or update/action |
| 201 | Resource created |
| 204 | Successful action with no response body |
| 400 | Malformed request or business-rule violation |
| 401 | Missing, expired, revoked, or invalid session |
| 403 | Authenticated but not authorized |
| 404 | Missing resource or resource not visible to caller |
| 409 | State conflict, duplicate period, or weekly overlap |
| 422 | Schema/field validation failure |
| 429 | Rate limit exceeded |
| 500 | Unexpected server error |

Use 404 consistently where exposing the existence of a restricted resource would leak information. Use 409 for validly formed requests that conflict with current state.

## Error body
All errors use `{ code, message, details?, requestId? }`. `message` may be Amharic for display. `code` is a stable machine-readable value; frontend logic must not parse human-readable messages. `requestId` is optional in the contract and reserved for future correlation support; the current backend omits it.

## Mutation conventions
- Use POST for creation and explicit workflow actions.
- Use PATCH for partial updates.
- Use PUT only for idempotent replacement operations such as recording the complete activity result.
- Soft deletion uses an explicit `POST .../deletion` action with a mandatory reason. Hard deletion is not supported.
- Mutations require authentication and backend authorization; frontend checks are only UX aids.
