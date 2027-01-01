# Technical Decisions: Database and Authentication

## AASTU Gibi Gubae Planning and Reporting API

**Status:** Accepted
**Date:** January 1, 2027

---

## 1. Context

The API serves the AASTU Gibi Gubae Planning and Reporting System: ten departments plus the Gibi Gubae Secretariat office prepare, manage, approve, and evaluate weekly, quarterly, half-year, and annual plans and reports.

The system needs to:

- Enforce organizational access rules with per-unit permissions.
- Preserve historical plans, reports, approvals, revisions, and deletion records.
- Prevent invalid data such as overlapping weekly plans for the same unit.
- Authenticate users through the university SSO while keeping authorization and sessions under application control.
- Run on infrastructure the team controls (Docker locally and on the deployment host).

This document records two foundational decisions: the choice of **PostgreSQL 18** as the database and **server-side sessions** instead of JSON Web Tokens (JWT) for authentication.

## 2. Summary

| Area | Decision |
|---|---|
| Database | PostgreSQL 18 (Docker image `postgres:18`) |
| Database access | SQLAlchemy 2 + `psycopg` 3, migrations with Alembic |
| Authentication | Opaque server-side session token stored hashed in `user_sessions` |
| Session transport | HttpOnly cookie (`gibigubae_session`) |
| Session expiry | Fixed 24 hours from sign-in (`SESSION_EXPIRE_MINUTES=1440`) |
| Removed alternatives | MySQL, SQLite, JWT (`pyjwt`, `JWT_*` settings) |

## 3. Decision: PostgreSQL 18

### 3.1 Why PostgreSQL

The database design in `docs/database-design/` was written for PostgreSQL, and the requirements map directly to PostgreSQL features:

1. **Exclusion constraint for weekly plans.** Weekly plans for the same organizational unit must not overlap. PostgreSQL expresses this directly with an exclusion constraint over the unit and date range (`full-database-design.md`, section on plans). MySQL has no equivalent; it would require application-level locking, which is easier to get wrong.
2. **JSONB for revision snapshots.** `record_revisions.snapshot` stores previous versions of different record types. JSONB supports indexing and querying of those snapshots without a schema change per revision type. MySQL's JSON type is less capable.
3. **Enforced constraints.** PostgreSQL enforces `CHECK`, unique, and foreign-key constraints reliably, including for percentage ranges and duplicate permissions.
4. **Transactional audit writes.** Approval events, activity logs, revisions, and the business changes they describe are written in one transaction and fail or succeed together.
5. **UUID primary keys and timestamps.** Native `UUID` and `timestamptz` types keep identifiers and audit timestamps consistent.
6. **Mature tooling in this stack.** SQLAlchemy 2 and Alembic support PostgreSQL first-class, including autogeneration and Alembic batch operations where needed.

### 3.2 Why not MySQL

- No exclusion constraints, so non-overlapping weekly plan ranges must be enforced in application code.
- JSON support is weaker than JSONB and lacks the indexing options used for revision snapshots.
- `CHECK` constraint enforcement depends on the engine version (not enforced before MySQL 8.0.16).
- Both drivers and a shared SQLAlchemy layer are not free: supporting MySQL would add workarounds for features the design already relies on.

### 3.3 Why not SQLite

SQLite was only ever a local placeholder. It cannot serve this system because it lacks exclusion constraints, JSONB, and concurrent multi-writer behavior needed by a multi-department deployment. A single database engine for development and production avoids dialect drift.

### 3.4 Version and runtime

- The Docker Compose service is pinned to `postgres:18`.
- Because PostgreSQL 18 stores its cluster at `/var/lib/postgresql/18/docker`, the named volume is mounted at `/var/lib/postgresql` (the image's declared volume location), not the pre-18 `/var/lib/postgresql/data` path.
- The container has a `pg_isready` healthcheck so the API and tests can wait for a healthy database.
- Connection settings (`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_PORT`) and `DATABASE_URL` live in `.env`; `.env` is not committed and all values are required.

## 4. Decision: Server-Side Sessions Instead of JWT

### 4.1 What we do

1. The user signs in with student ID and password through the university SSO. The application never stores the SSO password.
2. On success, the API creates a row in `user_sessions` and returns an opaque, randomly generated session token.
3. Only a hash of the token is stored (`token_hash`); the raw token is sent to the browser in an HttpOnly cookie named `gibigubae_session`.
4. Each authenticated request hashes the cookie value and looks up a matching, unexpired, unrevoked session, then loads the user and permissions.
5. Sessions have a fixed 24-hour expiry. `POST /auth/sign-out` revokes the session (`revoked_at`) and clears the cookie.
6. Sessions can also be revoked when an account is disabled, permissions change, or a security incident occurs.

### 4.2 Why sessions

1. **Revocation is required.** In this system, access can be removed at any time: a permission is withdrawn, a delegated manager is replaced, an administrator assignment ends, or an account is disabled. A stateless JWT stays valid until it expires; with a 24-hour lifetime that leaves a revoked user with up to a day of access. Blocking a JWT requires a server-side denylist or session table — in other words, the same database lookup as a session.
2. **Authorization already needs a database read.** Permissions are stored locally in `user_permissions` and `admin_assignments` and must be checked on every protected request. Verifying a session row costs no extra round trip compared with loading the user's permissions from a JWT subject claim.
3. **Logout and audit.** Sessions give the application a real logout (server-side revocation), a `last_used_at` record, and visibility into active sessions per user, which fits the system's "every action is recorded" requirement.
4. **No long-lived secret in the browser.** The token lives in an HttpOnly cookie, so page scripts cannot read or exfiltrate it; unlike `localStorage`-stored JWTs, an XSS bug does not hand over a reusable bearer token. The cookie is `Secure` in production and `SameSite` so cross-site requests do not carry it automatically.
5. **Simpler key management.** There is no signing key to rotate or leak (`JWT_SECRET` was removed). The only secret material is random per-session tokens, stored hashed, so a database leak does not expose usable sessions.
6. **The contract still works.** `openapi.yaml` uses a cookie security scheme and `POST /auth/sign-out`; the frontend sends requests with credentials and does not need a token. The project's working agreement already uses a single auth requirement on every endpoint except sign-in and health.

### 4.3 Trade-offs accepted

- **Stateful lookup.** Every request reads the session table. This is acceptable because permission checks already require a database read and the system is small (ten departments plus the Secretariat).
- **CSRF.** Cookie authentication requires CSRF protection on state-changing requests. `SameSite=Lax` covers normal navigation; cross-site deployments must set `SESSION_COOKIE_SAMESITE=none` with `SESSION_COOKIE_SECURE=true` and add an explicit CSRF token for `POST`/`PUT`/`PATCH`/`DELETE`.
- **Fixed expiry.** Sessions do not slide; users sign in again through SSO after 24 hours. This keeps `expires_at` deterministic and prevents indefinite sessions.

### 4.4 What was removed

- `pyjwt` dependency and the `JWT_SECRET`, `JWT_ALGORITHM`, and `JWT_EXPIRE_MINUTES` settings.
- The `bearer` / JWT security scheme and the `token` field in the `Session` response schema in `openapi.yaml`.

## 5. Configuration and Operations

All settings are required and read from `.env` by `pydantic-settings` (`src/app/core/config.py`); the application fails at startup if any variable is missing.

| Variable | Purpose |
|---|---|
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_PORT` | PostgreSQL 18 container settings used by `docker-compose.yml` |
| `DATABASE_URL` | SQLAlchemy URL (`postgresql+psycopg://...`) |
| `SESSION_COOKIE_NAME` | HttpOnly cookie name (`gibigubae_session`) |
| `SESSION_EXPIRE_MINUTES` | Fixed session lifetime (1440 = 24 hours) |
| `SESSION_COOKIE_SECURE` | `true` when served over HTTPS in production |
| `SESSION_COOKIE_SAMESITE` | `lax`, `strict`, or `none` |
| `SSO_BASE_URL` | SSO service base URL |
| `WEB_ORIGIN` | Allowed frontend origin for CORS |
| `APP_NAME`, `APP_VERSION`, `ENVIRONMENT`, `DEBUG` | Application metadata |

Database operations:

```bash
docker compose up -d db      # start PostgreSQL 18 and wait for healthy
uv run alembic upgrade head  # apply migrations (tables live on a separate branch)
uv run pytest                # includes checks that PostgreSQL 18 is reachable
```

## 6. Status

- Database infrastructure is in place: Docker Compose service, `.env` configuration, engine/session, and Alembic wiring.
- Session storage and authentication endpoints are implemented together with the models and API routes on their respective branches; the schema for `user_sessions` is defined in `docs/database-design/full-database-design.md`.
