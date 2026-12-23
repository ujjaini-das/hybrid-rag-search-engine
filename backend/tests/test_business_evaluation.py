
import pytest

from app.evaluation.business_evaluation import (
    ABSTAIN_LABEL,
    evaluate_business_classification,
)


def test_perfect_classification():
    y_true = ["Food", "Retail", "Technology", "Food"]
    y_pred = ["Food", "Retail", "Technology", "Food"]

    result = evaluate_business_classification(y_true, y_pred)

    assert result["accuracy"] == 1.0
    assert result["macro_precision"] == 1.0
    assert result["macro_recall"] == 1.0
    assert result["macro_f1"] == 1.0
    assert result["abstention_count"] == 0


def test_incorrect_classification():
    y_true = ["Food", "Retail", "Technology"]
    y_pred = ["Food", "Food", "Retail"]

    result = evaluate_business_classification(y_true, y_pred)

    assert result["accuracy"] == pytest.approx(1 / 3)
    assert result["macro_f1"] < 1.0


def test_manual_review_counts_as_abstention():
    y_true = ["Food", "Retail", "Technology"]
    y_pred = ["Food", None, "Technology"]

    result = evaluate_business_classification(y_true, y_pred)

    assert result["accuracy"] == pytest.approx(2 / 3)
    assert result["abstention_count"] == 1
    assert result["abstention_rate"] == pytest.approx(1 / 3)
    assert ABSTAIN_LABEL in result["confusion_matrix"]["labels"]


def test_per_class_metrics_are_generated():
    y_true = ["Food", "Retail", "Food", "Retail"]
    y_pred = ["Food", "Retail", "Retail", "Retail"]

    result = evaluate_business_classification(y_true, y_pred)

    assert "Food" in result["per_class_metrics"]
    assert "Retail" in result["per_class_metrics"]
    assert "precision" in result["per_class_metrics"]["Food"]
    assert "recall" in result["per_class_metrics"]["Food"]
    assert "f1_score" in result["per_class_metrics"]["Food"]


def test_empty_dataset_raises_error():
    with pytest.raises(ValueError):
        evaluate_business_classification([], [])


def test_mismatched_lengths_raise_error():
    with pytest.raises(ValueError):
        evaluate_business_classification(
            ["Food", "Retail"],
            ["Food"],
        )


def test_unknown_prediction_raises_error():
    with pytest.raises(ValueError):
        evaluate_business_classification(
            ["Food"],
            ["Unknown"],
        )


def test_unknown_ground_truth_label_raises_error():
    with pytest.raises(ValueError):
        evaluate_business_classification(
            ["Food", "Retail"],
            ["Food", "Retail"],
            labels=["Food"],
        )
