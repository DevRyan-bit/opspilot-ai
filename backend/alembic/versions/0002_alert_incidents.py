"""link incidents to alerts; make NOT NULL match the models

Revision ID: 0002_alert_incidents
Revises: 0001_initial
"""
import sqlalchemy as sa

from alembic import op

revision = "0002_alert_incidents"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

# table -> column -> value for any existing NULLs
REQUIRED = {
    "users": {"role": "'developer'", "is_active": "true", "created_at": "now()"},
    "user_activity_logs": {"created_at": "now()"},
    "applications": {"status": "'active'", "created_at": "now()"},
    "pipelines": {"provider": "'github'", "created_at": "now()"},
    "pipeline_runs": {"status": "'pending'", "trigger": "'manual'", "created_at": "now()"},
    "deployments": {"environment": "'test'", "status": "'pending'", "strategy": "'rolling'", "created_at": "now()"},
    "incidents": {"severity": "'medium'", "status": "'open'", "source": "'manual'", "detected_at": "now()", "created_at": "now()"},
    "security_scans": {"status": "'pending'", "critical_count": "0", "high_count": "0", "medium_count": "0", "low_count": "0", "created_at": "now()"},
    "health_checks": {"status": "'unknown'", "created_at": "now()"},
}


def upgrade() -> None:
    for table, columns in REQUIRED.items():
        for column, default in columns.items():
            op.execute(f"UPDATE {table} SET {column} = {default} WHERE {column} IS NULL")  # noqa: S608 - constants above
            op.alter_column(table, column, nullable=False)
    op.add_column("incidents", sa.Column("external_id", sa.String(100), nullable=True))
    op.create_index(
        "uq_incidents_unresolved_external_id", "incidents", ["external_id"],
        unique=True, postgresql_where=sa.text("status <> 'resolved'"),
    )


def downgrade() -> None:
    op.drop_index("uq_incidents_unresolved_external_id", table_name="incidents")
    op.drop_column("incidents", "external_id")
    for table, columns in REQUIRED.items():
        for column in columns:
            op.alter_column(table, column, nullable=True)
