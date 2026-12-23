
from app.classification import classification_pipeline


def test_rule_based_classification():
    result = classification_pipeline.classify_business(
        "Restaurant serving chicken burgers and pizza"
    )

    assert result["category"] == "Food"
    assert result["method"] == "rule_based"
    assert result["status"] == "classified"


def test_beverage_classification_uses_rules():
    result = classification_pipeline.classify_business(
        "Coffee shop serving espresso and cappuccino"
    )

    assert result["category"] == "Beverage"
    assert result["method"] == "rule_based"
    assert result["status"] == "classified"


def test_unknown_business_goes_to_ml(monkeypatch):
    def mock_predict(description):
        return {
            "category": "Technology",
            "confidence": 45.0,
            "status": "manual_review",
        }

    monkeypatch.setattr(
        classification_pipeline,
        "predict_category",
        mock_predict,
    )

    result = classification_pipeline.classify_business(
        "Automobile repair and servicing centre"
    )

    assert result["method"] == "machine_learning"
    assert result["category"] == "Technology"
    assert result["status"] == "manual_review"


def test_high_confidence_ml_prediction(monkeypatch):
    def mock_predict(description):
        return {
            "category": "Technology",
            "confidence": 85.0,
            "status": "classified",
        }

    monkeypatch.setattr(
        classification_pipeline,
        "predict_category",
        mock_predict,
    )

    result = classification_pipeline.classify_business(
        "A new business in an unfamiliar industry"
    )

    assert result["category"] == "Technology"
    assert result["method"] == "machine_learning"
    assert result["status"] == "classified"


def test_empty_description_goes_to_manual_review(monkeypatch):
    def mock_predict(description):
        raise AssertionError("ML should not run for empty input")

    monkeypatch.setattr(
        classification_pipeline,
        "predict_category",
        mock_predict,
    )

    result = classification_pipeline.classify_business("")

    assert result["category"] is None
    assert result["method"] == "none"
    assert result["status"] == "manual_review"


def test_ambiguous_rules_use_ml(monkeypatch):
    def mock_predict(description):
        return {
            "category": "Food",
            "confidence": 40.0,
            "status": "manual_review",
        }

    monkeypatch.setattr(
        classification_pipeline,
        "predict_category",
        mock_predict,
    )

    result = classification_pipeline.classify_business(
        "Coffee and chocolate business"
    )

    assert result["method"] == "machine_learning"
    assert result["status"] == "manual_review"
