# ADR-006: CSRF Origin Validation as the Safe Default

## Status

Accepted

## Date

2027-01-02

## Context

The backend authenticates requests with an HttpOnly session cookie (`gibigubae_session`). Cookie-authenticated state-changing requests (`POST`, `PUT`, `PATCH`, `DELETE`) require CSRF protection (`NFR-SEC-09`). The final production frontend/API topology, cookie domain, and exact CSRF mechanism remain `OPEN` (`API-07`), and the API contract does not define an anti-CSRF token endpoint.

## Decision

Implement defense in depth with `verify_csrf_origin` as a router-level dependency on `/api/v1`:

1. For unsafe methods, if an `Origin` header is present, reject the request with `403 FORBIDDEN` unless it matches the configured `WEB_ORIGIN` or the API's own origin.
2. If `Origin` is absent, apply the same check to `Referer` when present.
3. Requests from non-browser clients that omit both headers are allowed; such clients are not subject to browser cookie CSRF.
4. Keep `SameSite` and `Secure` configurable, and keep explicit credentialed CORS for `WEB_ORIGIN`.

## Alternatives considered

### Rely only on `SameSite` cookies
- Rejected as the sole control: `SameSite` behavior depends on browser and deployment topology (for example, separate sites or proxies), and does not satisfy defense-in-depth.

### Synchronizer or double-submit CSRF token
- Deferred: requires new contract surface and frontend coordination. The origin check gives protection now without changing the agreed endpoints; the team may still adopt tokens if production topology requires them.

### Reject every unsafe request missing both `Origin` and `Referer`
- Deferred: would break server-to-server clients and health checks that use session cookies only in unusual setups, and no such requirement is confirmed yet.

## Consequences

- Cross-origin browser mutations from unconfigured origins fail with `403 FORBIDDEN`.
- `WEB_ORIGIN` must be configured correctly in each deployment; changing the frontend origin requires configuration, not just CORS updates.
- The session cookie remains `SameSite`-scoped with `Secure` configurable by environment.
- Production topology and any future token-based CSRF mechanism remain `OPEN` under `API-07`.
