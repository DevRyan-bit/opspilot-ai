"""Bring the database to the latest schema. Run before the API starts; safe to run from several replicas at once."""
import sys
import time

from alembic import command
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import inspect, text
from sqlalchemy.exc import OperationalError

from app.db.session import engine

LOCK_ID = 7203114


def wait_for_database(seconds: int = 60) -> None:
    deadline = time.monotonic() + seconds
    while True:
        try:
            with engine.connect():
                return
        except OperationalError:
            if time.monotonic() > deadline:
                raise
            time.sleep(1)


def main() -> None:
    wait_for_database()
    config = Config("alembic.ini")
    with engine.connect() as conn:
        # Held until this connection closes; other replicas wait here, then find nothing left to do.
        conn.execute(text("SELECT pg_advisory_lock(:id)"), {"id": LOCK_ID})
        conn.commit()
        applied = set(MigrationContext.configure(conn).get_current_heads())
        tables = set(inspect(conn).get_table_names())
        conn.commit()
        known = {s.revision for s in ScriptDirectory.from_config(config).walk_revisions()}
        if applied - known:
            # This is an older release running after a rollback. Migrations must stay backward compatible for one release.
            print(f"Database is at a newer revision {sorted(applied - known)}; leaving it unchanged.", file=sys.stderr)
            return
        # Earlier versions created tables at startup without recording a migration version.
        if "users" in tables and not applied:
            command.stamp(config, "0001_initial")
        command.upgrade(config, "head")


if __name__ == "__main__":
    main()
