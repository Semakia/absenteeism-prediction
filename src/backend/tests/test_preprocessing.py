from datetime import date

import pandas as pd

from app.ml.preprocessing import (
    FEATURE_COLUMNS,
    build_feature_row,
    load_raw_dataset,
    preprocess_dataframe,
    reason_to_group,
)


def test_reason_codes_map_to_expected_groups():
    assert [reason_to_group(code) for code in (0, 1, 14, 15, 17, 18, 21, 22, 28)] == [
        4,
        1,
        1,
        2,
        2,
        3,
        3,
        4,
        4,
    ]


def test_feature_row_encodes_reason_date_and_education():
    row = build_feature_row(
        reason_for_absence=15,
        absence_date=date(2024, 1, 2),
        transportation_expense=100,
        distance_to_work=10,
        age=35,
        daily_work_load_average=250,
        body_mass_index=24,
        education=2,
        children=1,
        pets=0,
    )

    assert [row[f"reason_group_{group}"] for group in range(1, 5)] == [0, 1, 0, 0]
    assert row["month"] == 1
    assert row["day_of_week"] == 1
    assert row["is_higher_education"] == 1
    assert list(row) == FEATURE_COLUMNS


def test_preprocess_uses_median_and_strictly_greater_threshold():
    dataframe = pd.DataFrame(
        {
            "reason_for_absence": [1, 15, 22],
            "absence_date": [date(2024, 1, day) for day in (1, 2, 3)],
            "transportation_expense": [100, 100, 100],
            "distance_to_work": [10, 10, 10],
            "age": [35, 35, 35],
            "daily_work_load_average": [250, 250, 250],
            "body_mass_index": [24, 24, 24],
            "education": [1, 2, 1],
            "children": [0, 1, 0],
            "pets": [0, 0, 1],
            "absenteeism_time_in_hours": [1, 3, 8],
        }
    )

    features, target, threshold = preprocess_dataframe(dataframe)

    assert list(features.columns) == FEATURE_COLUMNS
    assert threshold == 3
    assert target.tolist() == [0, 0, 1]


def test_load_raw_dataset_renames_columns_and_parses_dates(tmp_path, raw_csv_bytes):
    csv_path = tmp_path / "absences.csv"
    csv_path.write_bytes(raw_csv_bytes)

    dataframe = load_raw_dataset(str(csv_path))

    assert "ID" not in dataframe.columns
    assert dataframe.loc[0, "absence_date"] == date(2024, 1, 1)
    assert dataframe.loc[0, "distance_to_work"] == 10
    assert dataframe.loc[0, "absenteeism_time_in_hours"] == 8
