
import re

from app.classification.category_rules import BUSINESS_CATEGORIES


def normalize_text(value):
    if value is None:
        return ""

    value = str(value).casefold()
    value = re.sub(r"[^a-z0-9\s]", " ", value)

    return " ".join(value.split())


def classify_with_rules(text):
    normalized_text = normalize_text(text)

    if not normalized_text:
        return {
            "category": None,
            "confidence": 0.0,
            "matched_keywords": [],
            "method": "rule_based",
            "status": "manual_review",
        }

    category_scores = {}

    for category, keywords in BUSINESS_CATEGORIES.items():
        matched_keywords = []

        for keyword in keywords:
            normalized_keyword = normalize_text(keyword)

            pattern = (
                r"(?<!\w)"
                + re.escape(normalized_keyword)
                + r"(?!\w)"
            )

            if re.search(pattern, normalized_text):
                matched_keywords.append(keyword)

        if matched_keywords:
            category_scores[category] = {
                "score": len(matched_keywords),
                "matched_keywords": matched_keywords,
            }

    if not category_scores:
        return {
            "category": None,
            "confidence": 0.0,
            "matched_keywords": [],
            "method": "rule_based",
            "status": "manual_review",
        }

    ranked_categories = sorted(
        category_scores.items(),
        key=lambda item: item[1]["score"],
        reverse=True,
    )

    best_category, best_result = ranked_categories[0]

    total_matches = sum(
        result["score"]
        for result in category_scores.values()
    )

    confidence = (
        best_result["score"] / total_matches
    ) * 100

    ambiguous = (
        len(ranked_categories) > 1
        and ranked_categories[0][1]["score"]
        == ranked_categories[1][1]["score"]
    )

    if ambiguous or confidence < 80:
        status = "manual_review"
    else:
        status = "classified"

    return {
        "category": best_category,
        "confidence": round(confidence, 2),
        "matched_keywords": best_result["matched_keywords"],
        "method": "rule_based",
        "status": status,
    }
