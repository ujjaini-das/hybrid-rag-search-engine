
import pandas as pd

from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
)

from app.data_quality.data_validator import validate_dataframe
from app.data_quality.duplicate_detector import detect_duplicates


def evaluate_data_quality(
    dataframe,
    ground_truth_invalid_rows,
    required_columns=None,
    expected_types=None,
    duplicate_subset=None,
):
    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("dataframe must be a pandas DataFrame.")

    if dataframe.empty:
        raise ValueError("Evaluation dataframe cannot be empty.")

    required_columns = required_columns or []
    expected_types = expected_types or {}

    ground_truth = set(ground_truth_invalid_rows)

    unknown_indices = ground_truth - set(dataframe.index)

    if unknown_indices:
        raise ValueError(
            f"Ground-truth indices not found: {sorted(unknown_indices)}"
        )

    validation = validate_dataframe(
        dataframe,
        required_columns=required_columns,
        expected_types=expected_types,
    )

    detected_invalid_rows = set(
        validation["invalid_row_indices"]
    )

    for column in required_columns:
        if column not in dataframe.columns:
            detected_invalid_rows.update(dataframe.index.tolist())
            continue

        missing_mask = dataframe[column].isna()

        blank_mask = dataframe[column].map(
            lambda value: isinstance(value, str) and not value.strip()
        )

        detected_invalid_rows.update(
            dataframe.index[missing_mask | blank_mask].tolist()
        )

    y_true = [
        int(index in ground_truth)
        for index in dataframe.index
    ]

    y_pred = [
        int(index in detected_invalid_rows)
        for index in dataframe.index
    ]

    precision = precision_score(
        y_true,
        y_pred,
        zero_division=0,
    )

    recall = recall_score(
        y_true,
        y_pred,
        zero_division=0,
    )

    f1 = f1_score(
        y_true,
        y_pred,
        zero_division=0,
    )

    duplicate_info = detect_duplicates(
        dataframe,
        subset=duplicate_subset,
    )

    total_cells = dataframe.shape[0] * dataframe.shape[1]

    missing_count = int(
        dataframe.isna().sum().sum()
    )

    duplicate_count = duplicate_info["duplicate_count"]

    return {
        "total_records": len(dataframe),
        "total_columns": len(dataframe.columns),
        "missing_values": {
            "count": missing_count,
            "rate": (
                missing_count / total_cells
                if total_cells else 0.0
            ),
        },
        "invalid_records": {
            "actual_count": len(ground_truth),
            "detected_count": len(detected_invalid_rows),
            "precision": float(precision),
            "recall": float(recall),
            "f1_score": float(f1),
            "detected_indices": sorted(detected_invalid_rows),
        },
        "duplicates": {
            "count": duplicate_count,
            "rate": duplicate_count / len(dataframe),
            "indices": duplicate_info["duplicate_indices"],
        },
        "validation_report": validation,
    }
