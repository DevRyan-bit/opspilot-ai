"""Bring the database to the latest schema. Run once before the API starts."""
from alembic.config import Config
from sqlalchemy import inspect

from alembic import command
from app.db.session import engine


def main() -> None:
    config = Config("alembic.ini")
    tables = set(inspect(engine).get_table_names())
    # Earlier versions created tables at startup without recording a migration version.
    if "users" in tables and "alembic_version" not in tables:
        command.stamp(config, "0001_initial")
    command.upgrade(config, "head")


if __name__ == "__main__":
    main()
