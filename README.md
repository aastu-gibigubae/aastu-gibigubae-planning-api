# AASTU Gibi Gubae Planning API

Backend for the AASTU Gibi Gubae Planning and Reporting System.

- Framework: FastAPI
- Contract: `openapi.yaml` (source of truth for the HTTP API)
- Working rules: `docs/WORKING_AGREEMENT.md`

## Project layout

```text
src/app/
  api/          # FastAPI routers (HTTP layer)
  core/         # config/settings
  models/       # SQLAlchemy models (database)
  schemas/      # Pydantic schemas (request/response)
  services/     # business/integration logic (SSO, progress, etc.)
tests/          # pytest tests
openapi.yaml    # API contract (keep in sync with frontend)
```

## Requirements

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) (recommended) or `pip`

## Setup (uv)

```bash
cp .env.example .env
uv sync --dev
uv run uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.
- Health check: `GET /api/v1/health`
- OpenAPI (FastAPI): `http://localhost:8000/docs`

## Setup (pip)

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --app-dir src --reload
```

## Tests

```bash
uv run pytest
# or
PYTHONPATH=src pytest
```

## Configuration

Environment variables (see `.env.example`):

- `APP_NAME` / `APP_VERSION` / `ENVIRONMENT` / `DEBUG`
- `DATABASE_URL` - SQLAlchemy database URL (default: local SQLite for dev)
- `SSO_BASE_URL` - AASTU Gibi Gubae SSO base URL
- `JWT_SECRET` / `JWT_ALGORITHM` / `JWT_EXPIRE_MINUTES` - API auth token settings
- `WEB_ORIGIN` - allowed frontend origin for CORS

## Development notes

- Follow `openapi.yaml` when implementing endpoints.
- Keep SSO calls isolated in `src/app/services/sso.py` (never log/store passwords).
- Progress calculation logic lives in `src/app/services/progress.py` (SRS 4.11).
- The SRS says "no permanent deletion"; implement deletions as status/flag changes.

## First implementation tasks

1. Database models + Alembic migrations (SRS section 6).
2. Auth (SSO sign-in) + JWT + permission checks.
3. Plans/activities/results endpoints.
4. Verification and activity log endpoints.
