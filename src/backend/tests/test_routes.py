from datetime import date
from pathlib import Path
from types import SimpleNamespace

from app.api.routes import data as data_routes
from app.api.routes import predictions as prediction_routes
from app.models.absence_record import AbsenceRecord
from app.models.employee import Employee
from app.models.model_version import ModelVersion


def add_model_version(database, *, version="older", is_active=False):
    model_version = ModelVersion(
        version=version,
        is_active=is_active,
        n_train_samples=40,
        n_test_samples=10,
        accuracy=0.8,
        precision=0.8,
        recall=0.8,
        f1_score=0.8,
        roc_auc=0.8,
        artifact_path="artifacts/model",
    )
    database.add(model_version)
    database.commit()
    return model_version


def test_employee_routes_create_and_list_employees(api_client):
    payload = {
        "first_name": "Ada",
        "last_name": "Lovelace",
        "transportation_expense": 120,
        "distance_to_work": 10,
        "age": 35,
        "daily_work_load_average": 250,
        "body_mass_index": 24,
        "education": 2,
        "pets": 1,
    }

    created = api_client.post("/api/v1/employees", json=payload)

    assert created.status_code == 201
    assert created.json()["first_name"] == "Ada"
    assert created.json()["pets"] == 1
    listed = api_client.get("/api/v1/employees?search=Ada")
    assert listed.status_code == 200
    assert [employee["id"] for employee in listed.json()] == [created.json()["id"]]


def test_protected_routes_require_authentication(unauthenticated_client):
    response = unauthenticated_client.get("/api/v1/employees")

    assert response.status_code == 401


def test_prediction_route_scores_and_archives_employee_prediction(
    api_client, database, monkeypatch
):
    employee = Employee(
        first_name="Ada",
        last_name="Lovelace",
        transportation_expense=120,
        distance_to_work=10,
        age=35,
        daily_work_load_average=250,
        body_mass_index=24,
        education=2,
        children=1,
        pets=0,
    )
    database.add(employee)
    add_model_version(database, version="active", is_active=True)
    database.refresh(employee)

    monkeypatch.setattr(
        prediction_routes,
        "load_model_bundle",
        lambda artifact_path: SimpleNamespace(version="active"),
    )
    monkeypatch.setattr(
        prediction_routes,
        "predict_one",
        lambda bundle, **features: (0.75, True),
    )

    response = api_client.post(
        "/api/v1/predictions/predict",
        json={
            "employee_id": employee.id,
            "reason_for_absence": 1,
            "absence_date": "2024-01-01",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "probability": 0.75,
        "is_excessive": True,
        "model_version": "active",
    }
    saved = api_client.get("/api/v1/predictions").json()
    assert len(saved) == 1
    assert saved[0]["input_features"]["distance_to_work"] == 10


def test_import_csv_route_returns_import_count(api_client, database, raw_csv_bytes):
    response = api_client.post(
        "/api/v1/data/import-csv",
        files={"file": ("absences.csv", raw_csv_bytes, "text/csv")},
    )

    assert response.status_code == 201
    assert response.json() == {"imported_records": 2}
    assert database.query(Employee).count() == 2
    assert database.query(AbsenceRecord).count() == 2

    reimport = api_client.post(
        "/api/v1/data/import-csv",
        files={"file": ("absences.csv", raw_csv_bytes, "text/csv")},
    )
    assert reimport.status_code == 201
    assert reimport.json() == {"imported_records": 0}
    assert database.query(Employee).count() == 2
    assert database.query(AbsenceRecord).count() == 2


def test_train_route_activates_new_model(api_client, database, tmp_path, monkeypatch):
    employee = Employee(
        first_name="Ada",
        last_name="Lovelace",
        transportation_expense=120,
        distance_to_work=10,
        age=35,
        daily_work_load_average=250,
        body_mass_index=24,
        education=2,
        children=1,
        pets=0,
    )
    database.add(employee)
    database.flush()
    database.add(
        AbsenceRecord(
            employee_id=employee.id,
            reason_for_absence=1,
            absence_date=date(2024, 1, 1),
            absenteeism_time_in_hours=8,
        )
    )
    add_model_version(database, version="old", is_active=True)

    result = SimpleNamespace(
        version="new",
        artifact_dir=Path(tmp_path) / "new",
        n_train_samples=40,
        n_test_samples=10,
        accuracy=0.9,
        precision=0.8,
        recall=0.85,
        f1_score=0.82,
        roc_auc=0.95,
        selected_model="Random Forest",
        cv_folds=5,
        cv_results={
            "Logistic Regression": {
                "accuracy_mean": 0.8,
                "accuracy_std": 0.1,
                "precision_mean": 0.8,
                "precision_std": 0.1,
                "recall_mean": 0.8,
                "recall_std": 0.1,
                "f1_score_mean": 0.8,
                "f1_score_std": 0.1,
                "roc_auc_mean": 0.8,
                "roc_auc_std": 0.1,
            },
            "Random Forest": {
                "accuracy_mean": 0.9,
                "accuracy_std": 0.1,
                "precision_mean": 0.9,
                "precision_std": 0.1,
                "recall_mean": 0.9,
                "recall_std": 0.1,
                "f1_score_mean": 0.9,
                "f1_score_std": 0.1,
                "roc_auc_mean": 0.9,
                "roc_auc_std": 0.1,
            },
        },
    )
    monkeypatch.setattr(data_routes, "train_and_evaluate", lambda *args: result)

    response = api_client.post("/api/v1/data/train")

    assert response.status_code == 200
    assert response.json()["version"] == "new"
    assert response.json()["selected_model"] == "Random Forest"
    assert response.json()["cv_folds"] == 5
    assert response.json()["cv_results"]["Random Forest"]["roc_auc_mean"] == 0.9
    versions = database.query(ModelVersion).order_by(ModelVersion.version).all()
    assert [(version.version, version.is_active) for version in versions] == [
        ("new", True),
        ("old", False),
    ]
