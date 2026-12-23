
import pandas as pd
import pytest

from app.evaluation.data_quality_evaluation import (
    evaluate_data_quality,
)


def sample_dataframe():
    return pd.DataFrame({
        "name": [
            "ABC Cafe",
            "Fresh Bites",
            None,
            "Tech Solutions",
            "ABC Cafe",
        ],
        "phone": [
            "9876543210",
            "9876543211",
            "9876543212",
            "invalid",
            "9876543210",
        ],
    })


def test_data_quality_metrics():
    dataframe = sample_dataframe()

    result = evaluate_data_quality(
        dataframe,
        ground_truth_invalid_rows=[2, 3],
        required_columns=["name"],
        expected_types={"phone": "integer"},
    )

    assert result["total_records"] == 5
    assert result["missing_values"]["count"] == 1
    assert result["invalid_records"]["actual_count"] == 2
    assert result["invalid_records"]["precision"] == 1.0
    assert result["invalid_records"]["recall"] == 1.0
    assert result["invalid_records"]["f1_score"] == 1.0


def test_duplicate_detection():
    dataframe = sample_dataframe()

    result = evaluate_data_quality(
        dataframe,
        ground_truth_invalid_rows=[2, 3],
        required_columns=["name"],
        expected_types={"phone": "integer"},
    )

    assert result["duplicates"]["count"] == 1
    assert result["duplicates"]["indices"] == [4]


def test_missing_value_rate():
    dataframe = sample_dataframe()

    result = evaluate_data_quality(
        dataframe,
        ground_truth_invalid_rows=[2, 3],
    )

    assert result["missing_values"]["rate"] == pytest.approx(
        1 / 10
    )


def test_perfect_invalid_detection():
    dataframe = pd.DataFrame({
        "name": ["A", None, "C"],
    })

    result = evaluate_data_quality(
        dataframe,
        ground_truth_invalid_rows=[1],
        required_columns=["name"],
    )

    assert result["invalid_records"]["precision"] == 1.0
    assert result["invalid_records"]["recall"] == 1.0
    assert result["invalid_records"]["f1_score"] == 1.0


def test_empty_dataframe_raises_error():
    with pytest.raises(ValueError):
        evaluate_data_quality(
            pd.DataFrame(),
            ground_truth_invalid_rows=[],
        )


def test_invalid_ground_truth_index_raises_error():
    dataframe = pd.DataFrame({
        "name": ["ABC", "XYZ"],
    })

    with pytest.raises(ValueError):
        evaluate_data_quality(
            dataframe,
            ground_truth_invalid_rows=[10],
        )


def test_missing_required_column():
    dataframe = pd.DataFrame({
        "business": ["ABC", "XYZ"],
    })

    result = evaluate_data_quality(
        dataframe,
        ground_truth_invalid_rows=[0, 1],
        required_columns=["name"],
    )

    assert result["invalid_records"]["recall"] == 1.0


def test_duplicate_subset():
    dataframe = pd.DataFrame({
        "name": ["ABC", "ABC", "XYZ"],
        "phone": ["111", "222", "333"],
    })

    result = evaluate_data_quality(
        dataframe,
        ground_truth_invalid_rows=[],
        duplicate_subset=["name"],
    )

    assert result["duplicates"]["count"] == 1
