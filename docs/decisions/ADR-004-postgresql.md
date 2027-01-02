# ADR-004: PostgreSQL 18 as the Database

## Status

Accepted

## Date

2027-01-01

## Context

The database must enforce relational integrity and support:

- Date-range exclusion for non-overlapping weekly plans per unit.
- JSONB snapshots for record revisions.
- Check/unique/foreign-key constraints.
- Transactional writes combining business changes and audit/history.
- UUID primary keys and `timestamptz`.

## Decision

Use **PostgreSQL 18** (`postgres:18`, Docker Compose locally) with SQLAlchemy 2 + psycopg 3 and Alembic migrations. Pin the Docker image to PostgreSQL 18 and mount the volume at `/var/lib/postgresql` (PostgreSQL 18 image layout).

## Alternatives considered

### MySQL
- No exclusion constraints for weekly period overlap.
- Weaker JSON support vs JSONB.
- Constraint enforcement/history differences.
- Rejected.

### SQLite
- No exclusion constraints or JSONB; weak concurrent multi-writer behavior; dialect drift from production.
- Rejected.

## Consequences

- Weekly overlap can be enforced by a PostgreSQL exclusion constraint.
- Revision snapshots use JSONB.
- Tests run against PostgreSQL 18, not a different engine.
- Development uses Docker Compose; production hosting must support PostgreSQL (`OPEN` verification for shared hosting).
