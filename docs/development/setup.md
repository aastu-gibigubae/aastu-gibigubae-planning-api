# Development Setup

**Status:** `CONFIRMED`; commands match the repository tooling.

## 1. Requirements

- Python 3.13+
- Docker with Docker Compose (PostgreSQL 18)
- uv
- Git

## 2. Environment

```bash
cp .env.example .env
```

Edit `.env` with local values. All variables listed in `.env.example` are required; startup fails if any is missing. Never commit `.env`.

Key variables:

- `APP_NAME`, `APP_VERSION`, `ENVIRONMENT`, `DEBUG`
- `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_PORT`
- `DATABASE_URL` (`postgresql+psycopg://...`)
- `SSO_BASE_URL`
- `SESSION_COOKIE_NAME`, `SESSION_EXPIRE_MINUTES`, `SESSION_COOKIE_SECURE`, `SESSION_COOKIE_SAMESITE`
- `WEB_ORIGIN`

## 3. Database

```bash
docker compose up -d db
docker compose ps        # wait for healthy
```

Stop with `docker compose down` (data persists in volume `postgres_data`).

## 4. Install and run

```bash
uv sync --dev
uv run uvicorn app.main:app --reload
```

API: `http://localhost:8000`
- Health: `GET /api/v1/health`
- Docs: `http://localhost:8000/docs`

Direct pip alternative:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --app-dir src --reload
```

## 5. Migrations

```bash
uv run alembic upgrade head
uv run alembic revision --autogenerate -m "describe change"
```

Alembic reads `DATABASE_URL` from `.env`.

## 6. Tests and lint

Start PostgreSQL first, then:

```bash
uv run ruff check .
uv run pytest
```

## 7. CI

GitHub Actions runs Ruff and pytest against a PostgreSQL 18 service container. See `.github/workflows/`.
