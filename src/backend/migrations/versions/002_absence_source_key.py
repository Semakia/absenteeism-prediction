"""Add stable source keys to imported absence rows.

Revision ID: 0002
Revises: 0001
"""

import hashlib
import json
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _source_key(source_id: str, values: dict) -> str:
    payload = {"source_id": source_id, **values}
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def upgrade() -> None:
    op.add_column(
        "absence_records",
        sa.Column("source_key", sa.String(length=64), nullable=True),
    )

    bind = op.get_bind()
    absence_records = sa.table(
        "absence_records",
        sa.column("id", sa.Integer),
        sa.column("employee_id", sa.Integer),
        sa.column("reason_for_absence", sa.Integer),
        sa.column("absence_date", sa.Date),
        sa.column("absenteeism_time_in_hours", sa.Integer),
        sa.column("source_key", sa.String(length=64)),
    )
    employees = sa.table(
        "employees",
        sa.column("id", sa.Integer),
        sa.column("last_name", sa.String(length=120)),
        sa.column("transportation_expense", sa.Float),
        sa.column("distance_to_work", sa.Float),
        sa.column("age", sa.Integer),
        sa.column("daily_work_load_average", sa.Float),
        sa.column("body_mass_index", sa.Float),
        sa.column("education", sa.Integer),
        sa.column("children", sa.Integer),
        sa.column("pets", sa.Integer),
    )
    rows = bind.execute(
        sa.select(
            absence_records.c.id,
            absence_records.c.reason_for_absence,
            absence_records.c.absence_date,
            absence_records.c.absenteeism_time_in_hours,
            employees.c.last_name,
            employees.c.transportation_expense,
            employees.c.distance_to_work,
            employees.c.age,
            employees.c.daily_work_load_average,
            employees.c.body_mass_index,
            employees.c.education,
            employees.c.children,
            employees.c.pets,
        ).select_from(
            absence_records.join(
                employees, absence_records.c.employee_id == employees.c.id
            )
        )
    ).mappings()

    seen_keys: set[str] = set()
    for row in rows:
        prefix = "Employee #"
        last_name = row["last_name"]
        if not last_name.startswith(prefix):
            continue
        source_id = last_name[len(prefix) :]
        values = {
            "reason_for_absence": int(row["reason_for_absence"]),
            "absence_date": row["absence_date"].isoformat(),
            "absenteeism_time_in_hours": int(row["absenteeism_time_in_hours"]),
            "transportation_expense": float(row["transportation_expense"]),
            "distance_to_work": float(row["distance_to_work"]),
            "age": int(row["age"]),
            "daily_work_load_average": float(row["daily_work_load_average"]),
            "body_mass_index": float(row["body_mass_index"]),
            "education": int(row["education"]),
            "children": int(row["children"]),
            "pets": int(row["pets"]),
        }
        key = _source_key(source_id, values)
        if key in seen_keys:
            continue
        seen_keys.add(key)
        bind.execute(
            absence_records.update()
            .where(absence_records.c.id == row["id"])
            .values(source_key=key)
        )

    op.create_index(
        "ix_absence_records_source_key",
        "absence_records",
        ["source_key"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_absence_records_source_key", table_name="absence_records")
    op.drop_column("absence_records", "source_key")
