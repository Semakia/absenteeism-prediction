import hashlib
import json
from io import BytesIO

import pandas as pd
from sqlalchemy.orm import Session

from app.ml.preprocessing import RAW_CSV_COLUMN_MAP
from app.models.absence_record import AbsenceRecord
from app.models.employee import Employee

# Sensible neutral defaults used only if a legacy row was somehow missing them.
_DEFAULT_EDUCATION = 1


def _source_key(source_id: str, values: dict) -> str:
    payload = {"source_id": source_id, **values}
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def import_raw_csv(db: Session, file_bytes: bytes) -> int:
    """Import a CSV shaped like the original `Absenteeism-data.csv` export.

    Each new row becomes an Employee plus one linked AbsenceRecord. Stable row
    fingerprints prevent duplicate imports while still allowing new rows to be
    added from updated CSV files. Returns the number of records inserted.

    Args:
    -----
        db (Session): SQLAlchemy session to use for the import.
        file_bytes (bytes): Raw bytes of the CSV file.
    Returns:
    -------
        int: Number of absence records imported.
    """
    df = pd.read_csv(BytesIO(file_bytes))
    df = df.rename(columns=RAW_CSV_COLUMN_MAP)
    df["absence_date"] = pd.to_datetime(df["absence_date"], format="%d/%m/%Y").dt.date

    source_keys = {
        source_key
        for (source_key,) in db.query(AbsenceRecord.source_key)
        .filter(AbsenceRecord.source_key.isnot(None))
        .all()
    }
    seen_keys: set[str] = set()
    imported = 0
    for row_number, row in enumerate(df.itertuples(index=False), start=1):
        source_id = getattr(row, "ID", row_number)
        if pd.isna(source_id):
            source_id = row_number
        source_id = str(int(source_id)) if isinstance(source_id, (int, float)) else str(source_id)

        education = (
            int(row.education)
            if not pd.isna(row.education)
            else _DEFAULT_EDUCATION
        )
        employee_values = {
            "transportation_expense": float(row.transportation_expense),
            "distance_to_work": float(row.distance_to_work),
            "age": int(row.age),
            "daily_work_load_average": float(row.daily_work_load_average),
            "body_mass_index": float(row.body_mass_index),
            "education": education,
            "children": int(row.children),
            "pets": int(row.pets),
        }
        absence_values = {
            "reason_for_absence": int(row.reason_for_absence),
            "absence_date": row.absence_date.isoformat(),
            "absenteeism_time_in_hours": int(row.absenteeism_time_in_hours),
        }
        source_key = _source_key(
            source_id, {**employee_values, **absence_values}
        )
        if source_key in source_keys or source_key in seen_keys:
            continue
        seen_keys.add(source_key)

        employee = Employee(
            first_name="Imported",
            last_name=f"Employee #{source_id}",
            **employee_values,
        )
        db.add(employee)
        db.flush()  # assign employee.id without committing yet
        db.add(
            AbsenceRecord(
                employee_id=employee.id,
                reason_for_absence=int(row.reason_for_absence),
                absence_date=row.absence_date,
                absenteeism_time_in_hours=int(row.absenteeism_time_in_hours),
                source_key=source_key,
            )
        )
        imported += 1

    db.commit()
    return imported
