from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import text

from app.db.session import SessionLocal, engine, get_db

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_engine_connects_to_postgresql_18():
    assert engine.dialect.name == "postgresql"

    with engine.connect() as connection:
        assert connection.execute(text("SELECT 1")).scalar_one() == 1
        server_version = connection.execute(text("SHOW server_version")).scalar_one()
        assert server_version.startswith("18.")


def test_session_can_query():
    session = SessionLocal()
    try:
        assert session.execute(text("SELECT 1")).scalar_one() == 1
    finally:
        session.close()


def test_get_db_dependency_yields_working_session():
    dependency = get_db()
    session = next(dependency)
    try:
        assert session.execute(text("SELECT 1")).scalar_one() == 1
    finally:
        dependency.close()


def test_transactional_ddl_round_trip():
    with engine.begin() as connection:
        connection.execute(text("CREATE TEMP TABLE db_probe (id integer)"))
        connection.execute(text("INSERT INTO db_probe (id) VALUES (1)"))
        assert connection.execute(text("SELECT id FROM db_probe")).scalar_one() == 1
        connection.rollback()

    with engine.connect() as connection:
        exists = connection.execute(
            text("SELECT to_regclass('pg_temp.db_probe')")
        ).scalar_one()
        assert exists is None


def test_alembic_config_loads_and_upgrades_to_head():
    config = Config(str(PROJECT_ROOT / "alembic.ini"))

    command.upgrade(config, "head")
    command.current(config)
