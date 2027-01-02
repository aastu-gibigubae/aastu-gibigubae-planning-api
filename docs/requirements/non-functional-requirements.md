# Non-Functional Requirements

**Status:** `CONFIRMED` where stated; unspecified numeric targets are `OPEN` and must not be invented.

## 1. Security

| ID | Requirement |
|---|---|
| NFR-SEC-01 | SSO credentials must never be logged. |
| NFR-SEC-02 | SSO access tokens must not be reused as application session tokens or exposed unnecessarily. |
| NFR-SEC-03 | Application session tokens must be cryptographically secure opaque tokens; only token hashes are stored. |
| NFR-SEC-04 | Protected requests validate the application session and perform backend authorization. |
| NFR-SEC-05 | Users cannot modify their own permissions or grant/revoke permissions above their authority. |
| NFR-SEC-06 | Only SSO-derived Overall Administrators can grant or revoke `GLOBAL_ALL`. `GLOBAL_ALL` holders can grant or revoke `UNIT_ALL` and individual unit permissions including `ASSIGN_PERMISSIONS`, but cannot grant or revoke `GLOBAL_ALL`. `UNIT_ALL` holders cannot grant or revoke `UNIT_ALL` or `GLOBAL_ALL`. |
| NFR-SEC-07 | Secrets are stored in environment variables and excluded from Git. |
| NFR-SEC-08 | Application sessions support expiration, revocation, and logout. |
| NFR-SEC-09 | Cookie-based session transport requires CSRF protection for state-changing requests when applicable. |

See [`../architecture/authentication-and-authorization.md`](../architecture/authentication-and-authorization.md).

## 2. Data integrity and accountability

| ID | Requirement |
|---|---|
| NFR-DATA-01 | Structural rules are enforced in PostgreSQL where practical: primary keys, foreign keys, unique/check constraints, indexes, and an exclusion constraint for weekly plan overlap. |
| NFR-DATA-02 | Audit entries are written in the same transaction as the business operation. If the operation fails, its audit entry must not be committed independently. |
| NFR-DATA-03 | Soft deletion and historical records remain traceable; no business record is hard-deleted. |
| NFR-DATA-04 | Permission assignment uniqueness accounts for PostgreSQL NULL behavior for global permissions. |
| NFR-DATA-05 | Period numbers, budget applicability, and completion percentages are validated. |
| NFR-DATA-06 | User and organizational-unit references remain valid after historical changes. |

See [`../database/data-integrity.md`](../database/data-integrity.md).

## 3. Maintainability and architecture

| ID | Requirement |
|---|---|
| NFR-ARCH-01 | Use a modular monolith; do not introduce microservices, Redis, Kafka, or Kubernetes without a demonstrated requirement. |
| NFR-ARCH-02 | Keep business logic independent of HTTP endpoints. |
| NFR-ARCH-03 | Keep database models separate from API schemas. |
| NFR-ARCH-04 | Centralize authorization checks in reusable services/dependencies. |
| NFR-ARCH-05 | Use service methods for important business operations and keep transactions consistent. |
| NFR-ARCH-06 | Avoid unnecessary abstractions and premature complexity. |
| NFR-ARCH-07 | Do not put business rules in frontend code; the frontend must not control approval status or authorization decisions. |
| NFR-ARCH-08 | Database schema changes are managed through Alembic migrations. |

## 4. Internationalization and calendar handling

| ID | Requirement |
|---|---|
| NFR-I18N-01 | The Phase 1 user interface is Amharic. |
| NFR-I18N-02 | The interface displays Ethiopian calendar dates; the backend stores Gregorian date values. |
| NFR-I18N-03 | The frontend converts Ethiopian dates to Gregorian before sending them to the API. |
| NFR-I18N-04 | No separate Ethiopian calendar year field is required in the database. |

## 5. Deployment and operations

| ID | Requirement |
|---|---|
| NFR-OPS-01 | During development the app runs directly on the development machine while PostgreSQL runs in Docker Compose. |
| NFR-OPS-02 | Docker packaging is not currently required for production because the intended hosting environment is shared hosting. |
| NFR-OPS-03 | Hosting support for Python/FastAPI and PostgreSQL must be verified before deployment. `OPEN` |
| NFR-OPS-04 | Configuration is loaded from environment variables via Pydantic Settings; the application fails at startup when required variables are missing. |
| NFR-OPS-05 | Backend PDF generation is excluded; PDF export belongs to the frontend. |
| NFR-OPS-06 | Notifications are excluded from Phase 1. |

## 6. Testing and quality

| ID | Requirement |
|---|---|
| NFR-QUAL-01 | Backend behavior is verified with pytest. |
| NFR-QUAL-02 | Code is linted with Ruff. |
| NFR-QUAL-03 | Each implementation roadmap phase is tested before proceeding to the next phase. |
| NFR-QUAL-04 | Database constraints are tested against PostgreSQL, not a different database engine. |

## 7. Unspecified performance targets

No concrete throughput, latency, or availability targets are stated in the current requirements. Treat them as `OPEN`; do not assume arbitrary numbers.
