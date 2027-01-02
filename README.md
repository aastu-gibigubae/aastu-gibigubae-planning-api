# AASTU Gibi Gubae Planning API

Backend for the AASTU Gibi Gubae Planning and Reporting System.

## Purpose

The system replaces the current practice of preparing departmental plans and reports in shared Google Docs with a centralized, structured platform for ten departments and the Gibi Gubae Secretariat office.

This API is the backend for that platform. It is responsible for:

- **Planning:** weekly, quarterly, half-year, and annual plans with their activities, budgets, and executive committee information.
- **Reporting and evaluation:** periodic reports, completion percentages, and progress calculation, including weekly task carry-over.
- **Approvals:** the draft → pending → approved lifecycle, with an approval history.
- **Access control:** authentication through the university SSO, with SSO-derived Overall Administrator status, explicit local unit permissions, and the `GLOBAL_ALL` / `UNIT_ALL` permission bundles.
- **History and accountability:** activity logs, record revisions, and soft deletion with reasons; nothing is permanently deleted.

The HTTP contract lives in `openapi.yaml` and is the source of truth shared with the web frontend. Documentation starts at `docs/README.md`: requirements, domain rules, architecture, database design, API conventions, development guides, and ADRs are split into focused documents. Working rules are in `docs/WORKING_AGREEMENT.md`; agent instructions are in `AGENTS.md`.

### Tech stack

- Python 3.13, FastAPI, Pydantic
- PostgreSQL 18 (Docker Compose), SQLAlchemy 2, psycopg 3, Alembic
- Server-side sessions delivered as an HttpOnly cookie (24h fixed expiry)
- SSO integration isolated in `src/app/services/sso.py`

## Project layout

```text
src/app/
  api/          # FastAPI routers (HTTP layer)
  core/         # config/settings
  models/       # SQLAlchemy models (database)
  schemas/      # Pydantic schemas (request/response)
  services/     # business/integration logic (SSO, progress, etc.)
migrations/     # Alembic migrations
tests/          # pytest tests
docs/           # modular documentation: requirements, domain, architecture, database, API, development, decisions
openapi.yaml    # API contract (keep in sync with frontend)
docker-compose.yml  # PostgreSQL 18 database service
alembic.ini     # Alembic configuration
```

## Requirements

- Python 3.13+
- [Docker](https://docs.docker.com/) with Docker Compose (for the PostgreSQL 18 database)
- [uv](https://docs.astral.sh/uv/) (recommended) or `pip`

## How to run

### 1. Configure the environment

```bash
cp .env.example .env
```

Edit `.env` and set `POSTGRES_PASSWORD`, `DATABASE_URL`, and any deployment-specific values. All variables listed in `.env.example` are required; the app fails at startup if one is missing.

### 2. Start the database

```bash
docker compose up -d db
docker compose ps        # wait until the db service shows "healthy"
```

The database runs PostgreSQL 18 with credentials from `.env`. Stop it with `docker compose down` (data is kept in the `postgres_data` volume).

### 3. Install dependencies and run the API

With uv:

```bash
uv sync --dev
uv run uvicorn app.main:app --reload
```

With pip:

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --app-dir src --reload
```

The API is available at `http://localhost:8000`:

- Health check: `GET /api/v1/health`
- Interactive docs (FastAPI): `http://localhost:8000/docs`

### 4. Run migrations

```bash
uv run alembic upgrade head
uv run alembic revision --autogenerate -m "describe change"
```

Alembic reads `DATABASE_URL` from `.env`; connection settings are in `alembic.ini` and `migrations/env.py`.

## Tests

Start the database first (`docker compose up -d db`); the tests verify that PostgreSQL 18 is reachable, that sessions and transactional DDL work, and that Alembic loads.

```bash
uv run pytest
# or
PYTHONPATH=src pytest
```

## Configuration

Environment variables (see `.env.example`). All of them are required; the app fails at startup if any is missing:

- `APP_NAME` / `APP_VERSION` / `ENVIRONMENT` / `DEBUG`
- `POSTGRES_DB` / `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_PORT` - PostgreSQL 18 container settings (used by `docker-compose.yml`)
- `DATABASE_URL` - PostgreSQL SQLAlchemy URL (`postgresql+psycopg://...`)
- `SSO_BASE_URL` - AASTU Gibi Gubae SSO base URL
- `SESSION_COOKIE_NAME` / `SESSION_EXPIRE_MINUTES` / `SESSION_COOKIE_SECURE` / `SESSION_COOKIE_SAMESITE` - opaque server-side session cookie settings (24h fixed expiry)
- `WEB_ORIGIN` - allowed frontend origin for CORS

Deployment note: set `SESSION_COOKIE_SECURE=true` when served over HTTPS; use `SESSION_COOKIE_SAMESITE=none` (with `secure=true`) only when the web app is on a different site, and protect state-changing requests against CSRF.

## Development notes

- Follow `openapi.yaml` when implementing endpoints.
- Keep SSO calls isolated in `src/app/services/sso.py` (never log/store passwords).
- Progress calculation logic lives in `src/app/services/progress.py` (SRS 4.11).
- The SRS says "no permanent deletion"; implement deletions as status/flag changes.

## First implementation tasks

1. Database models + Alembic migrations (SRS section 6).
2. Auth (SSO sign-in) + session cookie (HttpOnly, stored hashed in `user_sessions`) + permission checks.
3. Plans/activities/results endpoints.
4. Verification and activity log endpoints.
