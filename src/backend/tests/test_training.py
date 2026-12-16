import json
from datetime import date, timedelta

import pandas as pd
import pytest

from app.ml.predict import load_model_bundle, predict_one
from app.ml.train import train_and_evaluate


def make_training_data(sample_count=60):
    rows = []
    start_date = date(2024, 1, 1)
    for index in range(sample_count):
        excessive = index % 2
        rows.append(
            {
                "reason_for_absence": 1 if excessive else 26,
                "absence_date": start_date + timedelta(days=index),
                "transportation_expense": 100 + index,
                "distance_to_work": 5 + index % 20,
                "age": 25 + index % 30,
                "daily_work_load_average": 200 + index,
                "body_mass_index": 20 + index % 10,
                "education": 1 + index % 3,
                "children": index % 3,
                "pets": index % 2,
                "absenteeism_time_in_hours": 8 if excessive else 0,
            }
        )
    return pd.DataFrame(rows)


def test_training_rejects_too_few_records(tmp_path):
    with pytest.raises(ValueError, match="need >= 20"):
        train_and_evaluate(make_training_data(19), tmp_path)


def test_training_rejects_data_with_only_one_target_class(tmp_path):
    dataframe = make_training_data()
    dataframe["absenteeism_time_in_hours"] = 0

    with pytest.raises(ValueError, match="at least two records in each target class"):
        train_and_evaluate(dataframe, tmp_path)


def test_training_saves_artifacts_and_evaluates_held_out_data(tmp_path):
    result = train_and_evaluate(make_training_data(), tmp_path, test_size=0.25)

    assert result.n_train_samples == 45
    assert result.n_test_samples == 15
    assert 0 <= result.accuracy <= 1
    assert 0 <= result.precision <= 1
    assert 0 <= result.recall <= 1
    assert 0 <= result.f1_score <= 1
    assert 0 <= result.roc_auc <= 1
    assert result.threshold_hours == 4
    assert result.selected_model in {"Logistic Regression", "Random Forest"}
    assert result.cv_folds == 5
    assert result.selected_model == max(
        result.cv_results, key=lambda name: result.cv_results[name]["roc_auc_mean"]
    )
    assert set(result.cv_results) == {"Logistic Regression", "Random Forest"}
    for metrics in result.cv_results.values():
        for metric in ("accuracy", "precision", "recall", "f1_score", "roc_auc"):
            assert 0 <= metrics[f"{metric}_mean"] <= 1
            assert metrics[f"{metric}_std"] >= 0
    assert (result.artifact_dir / "model.joblib").is_file()
    assert (result.artifact_dir / "scaler.joblib").is_file()

    metadata = json.loads((result.artifact_dir / "metadata.json").read_text())
    assert metadata["version"] == result.version
    assert metadata["threshold_hours"] == result.threshold_hours
    assert metadata["selected_model"] == result.selected_model
    assert metadata["cv_folds"] == result.cv_folds
    assert metadata["cv_results"] == result.cv_results

    bundle = load_model_bundle(result.artifact_dir)
    probability, is_excessive = predict_one(
        bundle,
        reason_for_absence=1,
        absence_date=date(2024, 3, 1),
        transportation_expense=120,
        distance_to_work=10,
        age=35,
        daily_work_load_average=250,
        body_mass_index=24,
        education=2,
        children=1,
        pets=0,
    )
    assert 0 <= probability <= 1
    assert is_excessive is (probability >= 0.5)
