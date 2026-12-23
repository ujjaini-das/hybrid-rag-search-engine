
from app.classification.rule_classifier import classify_with_rules


def test_food_classification():
    result = classify_with_rules(
        "Fresh chicken burger and pizza restaurant"
    )

    assert result["category"] == "Food"
    assert result["status"] == "classified"
    assert result["confidence"] == 100.0


def test_beverage_classification():
    result = classify_with_rules(
        "Freshly brewed cappuccino and espresso"
    )

    assert result["category"] == "Beverage"
    assert result["status"] == "classified"


def test_dessert_classification():
    result = classify_with_rules(
        "Chocolate cake and ice cream"
    )

    assert result["category"] == "Dessert"
    assert result["status"] == "classified"


def test_unknown_business():
    result = classify_with_rules(
        "XYZ enterprise services"
    )

    assert result["category"] is None
    assert result["status"] == "manual_review"


def test_empty_input():
    result = classify_with_rules("")

    assert result["category"] is None
    assert result["confidence"] == 0.0
    assert result["status"] == "manual_review"


def test_ambiguous_classification():
    result = classify_with_rules(
        "Coffee cake and espresso"
    )

    assert result["status"] == "manual_review"
