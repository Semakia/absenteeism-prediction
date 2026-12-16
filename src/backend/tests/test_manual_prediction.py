from datetime import date

import numpy as np

from app.ml.predict import ModelBundle, predict_one
from app.schemas.prediction import ManualEmployeeFeatures


class IdentityScaler:
    def transform(self, features):
        return features


class FixedProbabilityModel:
    def predict_proba(self, features):
        return np.array([[0.25, 0.75]])


def test_manual_features_match_prediction_inputs():
    features = ManualEmployeeFeatures(
        transportation_expense=100,
        distance_to_work=10,
        age=35,
        daily_work_load_average=250,
        body_mass_index=24,
        education=2,
    )
    bundle = ModelBundle(
        version="test",
        model=FixedProbabilityModel(),
        scaler=IdentityScaler(),
        feature_columns=[],
        threshold_hours=3,
    )

    probability, is_excessive = predict_one(
        bundle,
        reason_for_absence=1,
        absence_date=date(2026, 12, 16),
        **features.model_dump(),
    )

    assert probability == 0.75
    assert is_excessive is True
