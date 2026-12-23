
def evaluate_matches(predictions, actual_labels):
    if len(predictions) != len(actual_labels):
        raise ValueError(
            "Predictions and actual labels must have equal lengths."
        )

    if not predictions:
        raise ValueError("Evaluation dataset cannot be empty.")

    true_positive = 0
    false_positive = 0
    false_negative = 0
    true_negative = 0
    manual_review = 0

    for prediction, actual in zip(predictions, actual_labels):

        predicted_match = (
            prediction["decision"] == "auto_match"
        )

        if prediction["decision"] == "manual_review":
            manual_review += 1

        if predicted_match and actual:
            true_positive += 1

        elif predicted_match and not actual:
            false_positive += 1

        elif not predicted_match and actual:
            false_negative += 1

        else:
            true_negative += 1

    precision = (
        true_positive / (true_positive + false_positive)
        if true_positive + false_positive else 0.0
    )

    recall = (
        true_positive / (true_positive + false_negative)
        if true_positive + false_negative else 0.0
    )

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0.0
    )

    total = len(predictions)

    return {
        "total_records": total,
        "true_positive": true_positive,
        "false_positive": false_positive,
        "false_negative": false_negative,
        "true_negative": true_negative,
        "manual_review": manual_review,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "automatic_match_rate": round(
            (true_positive + false_positive) / total,
            4
        ),
        "manual_review_rate": round(
            manual_review / total,
            4
        )
    }
