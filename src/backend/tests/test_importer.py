from app.ml.importer import import_raw_csv
from app.models.absence_record import AbsenceRecord
from app.models.employee import Employee


def test_import_raw_csv_creates_linked_employees_and_absences(database, raw_csv_bytes):
    imported_count = import_raw_csv(database, raw_csv_bytes)

    employees = database.query(Employee).order_by(Employee.id).all()
    absences = database.query(AbsenceRecord).order_by(AbsenceRecord.id).all()

    assert imported_count == 2
    assert len(employees) == len(absences) == 2
    assert employees[0].last_name == "Employee #1"
    assert employees[0].education == 2
    assert employees[1].education == 1
    assert absences[0].employee_id == employees[0].id
    assert absences[0].absence_date.isoformat() == "2024-01-01"
    assert absences[1].employee_id == employees[1].id
    assert absences[1].absenteeism_time_in_hours == 2
    assert all(len(absence.source_key) == 64 for absence in absences)


def test_import_raw_csv_is_idempotent(database, raw_csv_bytes):
    assert import_raw_csv(database, raw_csv_bytes) == 2
    assert import_raw_csv(database, raw_csv_bytes) == 0

    updated_csv = raw_csv_bytes + (
        b"3,15,03/01/2024,200,30,50,350,28,3,2,1,16\n"
    )
    assert import_raw_csv(database, updated_csv) == 1
    assert import_raw_csv(database, updated_csv) == 0
    assert import_raw_csv(database, raw_csv_bytes) == 0

    assert database.query(Employee).count() == 3
    assert database.query(AbsenceRecord).count() == 3
