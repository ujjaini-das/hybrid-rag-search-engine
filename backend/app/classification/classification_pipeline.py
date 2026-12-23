
from app.classification.rule_classifier import classify_with_rules
from app.classification.ml_classifier import predict_category


def classify_business(
    description,
    rule_threshold=80,
    ml_threshold=65,
):
    if description is None or not str(description).strip():
        return {
            "description": description,
            "category": None,
            "confidence": 0.0,
            "method": "none",
            "status": "manual_review",
            "reason": "Empty business description",
        }

    description = str(description).strip()

    rule_result = classify_with_rules(description)

    if (
        rule_result.get("category") is not None
        and rule_result.get("status") == "classified"
        and rule_result.get("confidence", 0) >= rule_threshold
    ):
        return {
            "description": description,
            "category": rule_result["category"],
            "confidence": rule_result["confidence"],
            "method": "rule_based",
            "status": "classified",
            "matched_keywords": rule_result.get("matched_keywords", []),
            "reason": "Reliable rule-based match",
        }

    ml_result = predict_category(description)

    ml_confidence = float(ml_result.get("confidence", 0))
    ml_category = ml_result.get("category")

    if ml_category is not None and ml_confidence >= ml_threshold:
        status = "classified"
        reason = "ML confidence threshold satisfied"
    else:
        status = "manual_review"
        reason = "ML prediction requires human verification"

    return {
        "description": description,
        "category": ml_category,
        "confidence": round(ml_confidence, 2),
        "method": "machine_learning",
        "status": status,
        "matched_keywords": rule_result.get("matched_keywords", []),
        "reason": reason,
        "rule_result": rule_result,
    }
