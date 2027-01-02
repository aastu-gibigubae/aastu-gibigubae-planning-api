# ADR-002: Server-Side Session Management Instead of JWT

## Status

Accepted (backend session mechanism). Frontend transport confirmation remains `OPEN`.

## Date

2027-01-01

## Context

Users authenticate through the AASTU Gibi Gubae SSO. The application needs its own session credentials because:

- Access can be revoked at any time (permission withdrawal, role change, account disablement).
- Authorization requires local permission data on every protected request.
- Logout and session visibility are required for audit/accountability.
- The SSO token must not be treated as the application session token.

## Decision

Use opaque, cryptographically random server-side session tokens:

1. After successful SSO sign-in, create a row in `user_sessions` and issue an opaque token.
2. Store only `token_hash` in the database.
3. Support `expires_at`, `revoked_at`, and `last_used_at`.
4. Validate the session and load user/permissions on every protected request.
5. Logout revokes the session.

Current transport: send the raw token in an HttpOnly cookie named `gibigubae_session` (fixed 24-hour expiry by default). The frontend transport mechanism is to be confirmed with the frontend team.

## Alternatives considered

### JWT access tokens
- Pros: stateless validation.
- Cons: revocation needs a denylist/session table anyway; 24-hour tokens leave revoked users with access; signing-key management; browser storage risks.
- Rejected: revocation and local authorization checks make a database session lookup necessary regardless.

### Reuse SSO token as application session
- Rejected: couples application sessions to SSO token lifetime/claims, prevents independent expiry/revocation, and violates the boundary between SSO authentication and application sessions.

## Consequences

- Every protected request performs a session lookup; acceptable because authorization already reads local permissions.
- Cookie transport requires CSRF protection on state-changing requests and appropriate `Secure`/`SameSite` settings.
- Fixed expiry means users re-authenticate after expiry; sessions do not slide.
- A database leak exposes only token hashes, not usable raw tokens.
