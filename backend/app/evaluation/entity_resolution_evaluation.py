
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)


def evaluate_entity_resolution(
    y_true,
    y_pred,
):
    if len(y_true) != len(y_pred):
        raise ValueError(
            "y_true and y_pred must contain the same number of records."
        )

    if not y_true:
        raise ValueError("Evaluation data cannot be empty.")

    allowed_values = {0, 1, False, True}

    if any(value not in allowed_values for value in y_true):
        raise ValueError("Ground-truth values must be binary: 0 or 1.")

    if any(value not in allowed_values for value in y_pred):
        raise ValueError("Predicted values must be binary: 0 or 1.")

    true_values = [int(value) for value in y_true]
    predicted_values = [int(value) for value in y_pred]

    precision = precision_score(
        true_values,
        predicted_values,
        zero_division=0,
    )

    recall = recall_score(
        true_values,
        predicted_values,
        zero_division=0,
    )

    f1 = f1_score(
        true_values,
        predicted_values,
        zero_division=0,
    )

    matrix = confusion_matrix(
        true_values,
        predicted_values,
        labels=[0, 1],
    )

    true_negative, false_positive, false_negative, true_positive = (
        matrix.ravel()
    )

    non_match_count = true_negative + false_positive

    false_match_rate = (
        false_positive / non_match_count
        if non_match_count
        else 0.0
    )

    return {
        "total_pairs": len(true_values),
        "true_matches": int(true_positive),
        "true_non_matches": int(true_negative),
        "false_matches": int(false_positive),
        "missed_matches": int(false_negative),
        "precision": float(precision),
        "recall": float(recall),
        "f1_score": float(f1),
        "false_match_rate": float(false_match_rate),
        "confusion_matrix": {
            "labels": ["non_match", "match"],
            "values": matrix.tolist(),
        },
    }
