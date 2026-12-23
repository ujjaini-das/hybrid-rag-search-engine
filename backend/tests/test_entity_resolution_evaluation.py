
import pytest

from app.evaluation.entity_resolution_evaluation import (
    evaluate_entity_resolution,
)


def test_perfect_entity_resolution():
    result = evaluate_entity_resolution(
        [1, 0, 1, 0],
        [1, 0, 1, 0],
    )

    assert result["precision"] == 1.0
    assert result["recall"] == 1.0
    assert result["f1_score"] == 1.0
    assert result["false_match_rate"] == 0.0


def test_false_matches_are_detected():
    result = evaluate_entity_resolution(
        [1, 0, 1, 0],
        [1, 1, 0, 0],
    )

    assert result["false_matches"] == 1
    assert result["missed_matches"] == 1
    assert result["false_match_rate"] == 0.5


def test_precision_and_recall():
    result = evaluate_entity_resolution(
        [1, 1, 0, 0],
        [1, 0, 1, 0],
    )

    assert result["precision"] == 0.5
    assert result["recall"] == 0.5
    assert result["f1_score"] == 0.5


def test_no_predicted_matches():
    result = evaluate_entity_resolution(
        [1, 1, 0, 0],
        [0, 0, 0, 0],
    )

    assert result["precision"] == 0.0
    assert result["recall"] == 0.0
    assert result["f1_score"] == 0.0


def test_no_actual_non_matches():
    result = evaluate_entity_resolution(
        [1, 1, 1],
        [1, 0, 1],
    )

    assert result["false_match_rate"] == 0.0


def test_empty_dataset_raises_error():
    with pytest.raises(ValueError):
        evaluate_entity_resolution([], [])


def test_mismatched_lengths_raise_error():
    with pytest.raises(ValueError):
        evaluate_entity_resolution([1, 0], [1])


def test_invalid_values_raise_error():
    with pytest.raises(ValueError):
        evaluate_entity_resolution([1, 2], [1, 0])
