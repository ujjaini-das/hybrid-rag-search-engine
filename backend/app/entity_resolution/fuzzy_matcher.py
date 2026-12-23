
from rapidfuzz import fuzz

from app.entity_resolution.normalizer import (
    normalize_name,
    normalize_address,
    normalize_phone,
)


def match_records(
    record_a,
    record_b,
    name_field="name",
    address_field="address",
    phone_field="phone",
    auto_match_threshold=90,
    review_threshold=70,
):
    if name_field not in record_a or name_field not in record_b:
        raise ValueError("Both records must contain a name field.")

    name_a = normalize_name(record_a[name_field])
    name_b = normalize_name(record_b[name_field])

    if not name_a or not name_b:
        raise ValueError("Business names cannot be empty.")

    name_score = (
        fuzz.ratio(name_a, name_b) * 0.5
        + fuzz.token_sort_ratio(name_a, name_b) * 0.5
    )

    address_a = normalize_address(record_a.get(address_field))
    address_b = normalize_address(record_b.get(address_field))

    phone_a = normalize_phone(record_a.get(phone_field))
    phone_b = normalize_phone(record_b.get(phone_field))

    scores = {
        "name": round(name_score, 2)
    }

    weights = {
        "name": 0.65
    }

    if address_a and address_b:
        scores["address"] = round(
            fuzz.ratio(address_a, address_b), 2
        )
        weights["address"] = 0.20

    if phone_a and phone_b:
        scores["phone"] = (
            100.0 if phone_a == phone_b else 0.0
        )
        weights["phone"] = 0.15

    total_weight = sum(weights.values())

    confidence = sum(
        scores[field] * weight
        for field, weight in weights.items()
    ) / total_weight

    phone_conflict = bool(
        phone_a and phone_b and phone_a != phone_b
    )

    address_conflict = bool(
        address_a
        and address_b
        and scores.get("address", 100) < 45
    )

    conflicts = {
        "phone_conflict": phone_conflict,
        "address_conflict": address_conflict,
    }

    strong_name_match = name_score >= 70

    strong_identity_conflict = (
        phone_conflict or address_conflict
    )

    if (
        confidence >= auto_match_threshold
        and not strong_identity_conflict
    ):
        decision = "auto_match"

    elif (
        confidence >= review_threshold
        or (
            strong_name_match
            and strong_identity_conflict
        )
    ):
        decision = "manual_review"

    else:
        decision = "no_match"

    return {
        "confidence": round(confidence, 2),
        "decision": decision,
        "scores": scores,
        "conflicts": conflicts,
        "normalized": {
            "name_a": name_a,
            "name_b": name_b,
            "address_a": address_a,
            "address_b": address_b,
            "phone_a": phone_a,
            "phone_b": phone_b,
        },
    }
