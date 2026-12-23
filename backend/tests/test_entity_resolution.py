
import pytest

from app.entity_resolution.normalizer import (
    normalize_name,
    normalize_address,
    normalize_phone
)

from app.entity_resolution.fuzzy_matcher import match_records

from app.entity_resolution.match_evaluator import evaluate_matches


def test_name_normalization():
    assert normalize_name("McDonald's Ltd") == "mcdonalds"


def test_address_normalization():
    assert normalize_address(
        "Park Street, Kolkata"
    ) == "park st kolkata"


def test_phone_normalization():
    assert normalize_phone("+91 98765-43210") == "919876543210"


def test_identical_businesses():
    a = {
        "name": "McDonalds Ltd",
        "address": "Park Street Kolkata",
        "phone": "9876543210"
    }

    b = {
        "name": "McDonalds Limited",
        "address": "Park St Kolkata",
        "phone": "9876543210"
    }

    result = match_records(a, b)

    assert result["decision"] == "auto_match"
    assert result["confidence"] == 100.0


def test_conflicting_phone_numbers():
    a = {
        "name": "Starbucks NYC",
        "phone": "9876543210"
    }

    b = {
        "name": "Starbucks NYC",
        "phone": "9999999999"
    }

    result = match_records(a, b)

    assert result["decision"] == "manual_review"
    assert result["conflicts"]["phone_conflict"] is True


def test_different_businesses():
    a = {"name": "Starbucks Coffee"}
    b = {"name": "Dominos Pizza"}

    result = match_records(a, b)

    assert result["decision"] == "no_match"


def test_matching_evaluation():
    predictions = [
        {"decision": "auto_match"},
        {"decision": "auto_match"},
        {"decision": "no_match"},
        {"decision": "manual_review"}
    ]

    actual_labels = [True, False, False, True]

    result = evaluate_matches(
        predictions,
        actual_labels
    )

    assert result["true_positive"] == 1
    assert result["false_positive"] == 1
    assert result["false_negative"] == 1
    assert result["true_negative"] == 1
    assert result["manual_review"] == 1

    assert result["precision"] == 0.5
    assert result["recall"] == 0.5
    assert result["f1_score"] == 0.5


def test_evaluation_length_mismatch():
    with pytest.raises(ValueError):
        evaluate_matches(
            [{"decision": "auto_match"}],
            []
        )
