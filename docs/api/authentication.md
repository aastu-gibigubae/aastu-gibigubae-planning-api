# Authentication and session API

## Sign-in flow

1. The frontend sends `studentId` and `password` to `POST /api/v1/auth/sign-in`.
2. The backend calls the institutional SSO sign-in endpoint. The frontend never communicates directly with the SSO using the user's password.
3. On successful SSO authentication, the backend upserts the SSO user by stable SSO user ID.
4. The backend reads the SSO `admin` field. The known values `sub_admin`, `admin`, and `super_admin` all map to the application's **Overall Administrator** authority. SSO `role` values such as `member` or `student` do not determine administrator status.
5. The backend creates a cryptographically random opaque local session token, stores only its hash in `user_sessions`, and sets the `gibigubae_session` cookie.
6. The API returns the local user representation. It must not return the SSO access token or the raw local session token.

## Session storage and validation

- PostgreSQL is the authoritative session store for the MVP.
- Store a hash of the opaque token, not the plaintext token.
- Store user ID, expiry, creation time, last-used time, and revocation time.
- Index the token hash and expiry/revocation lookup fields as appropriate.
- On each authenticated request, validate that the session exists, is not revoked, and has not expired.
- `POST /auth/sign-out` revokes the current session and clears the cookie.
- A change to a user's SSO administrator classification updates the local derived administrator flag; do not delete their otherwise-valid local session solely because that classification changed.

## SSO synchronization

- Synchronize the authenticating user at login.
- Run full directory synchronization daily.
- `POST /admin/sso-sync` provides an explicit operational/manual trigger.
- SSO synchronization updates SSO-owned profile and administrator fields, but never overwrites local permission grants.
- When `admin` is one of `sub_admin`, `admin`, or `super_admin`, set `isOverallAdministrator = true`. When the SSO value changes to a non-admin or null value, set it to false.
- Unknown future SSO admin values must fail closed as non-administrator until explicitly reviewed; retain the raw value for diagnostics.
- Do not assume `GET /api/v1/users` is a complete, stable, unpaginated directory. Verify pagination and total-result behavior in the SSO contract before relying on full synchronization.

## Cookie and browser requirements

The current contract retains the cookie approach from the supplied OpenAPI draft. Cookie attributes must be selected for the actual deployment topology:

- `HttpOnly` always.
- `Secure` in production.
- A deliberate `SameSite` policy.
- Explicit allowed frontend origins and credentialed CORS configuration.
- CSRF protection appropriate to the deployment's site/origin topology for state-changing requests. The current implementation validates the `Origin` header (falling back to `Referer`) on `POST`, `PUT`, `PATCH`, and `DELETE` requests against the configured `WEB_ORIGIN` and the API's own origin; cross-origin values are rejected with `403`. Requests from non-browser clients that omit both headers are allowed, and the configured `SameSite` cookie policy remains part of the defense.

The exact production cookie domain, SameSite value, CSRF mechanism, session lifetime, and idle timeout remain open decisions. Do not hard-code an assumed one-hour local session merely because the SSO access token currently reports a one-hour lifetime.
