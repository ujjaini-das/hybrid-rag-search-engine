
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    precision_recall_fscore_support,
    classification_report,
)

from app.classification.classification_pipeline import classify_business


ABSTAIN_LABEL = "__manual_review__"


def evaluate_business_classification(
    y_true,
    y_pred,
    labels=None,
):
    if len(y_true) != len(y_pred):
        raise ValueError(
            "y_true and y_pred must contain the same number of records."
        )

    if not y_true:
        raise ValueError("Evaluation data cannot be empty.")

    if any(label is None for label in y_true):
        raise ValueError("Ground-truth labels cannot contain None.")

    if ABSTAIN_LABEL in y_true:
        raise ValueError(
            f"Ground-truth labels cannot contain {ABSTAIN_LABEL}."
        )

    class_labels = sorted(
        set(labels) if labels is not None else set(y_true)
    )

    if not class_labels:
        raise ValueError("At least one classification label is required.")

    unknown_labels = set(y_true) - set(class_labels)

    if unknown_labels:
        raise ValueError(
            f"Ground-truth labels missing from labels: {sorted(unknown_labels)}"
        )

    normalized_predictions = [
        prediction if prediction is not None else ABSTAIN_LABEL
        for prediction in y_pred
    ]

    unknown_predictions = (
        set(normalized_predictions)
        - set(class_labels)
        - {ABSTAIN_LABEL}
    )

    if unknown_predictions:
        raise ValueError(
            f"Unknown predicted labels: {sorted(unknown_predictions)}"
        )

    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true,
        normalized_predictions,
        labels=class_labels,
        average="macro",
        zero_division=0,
    )

    matrix_labels = class_labels + [ABSTAIN_LABEL]

    matrix = confusion_matrix(
        y_true,
        normalized_predictions,
        labels=matrix_labels,
    )

    report = classification_report(
        y_true,
        normalized_predictions,
        labels=class_labels,
        output_dict=True,
        zero_division=0,
    )

    abstention_count = normalized_predictions.count(ABSTAIN_LABEL)
    total_records = len(y_true)

    return {
        "total_records": total_records,
        "accuracy": float(
            accuracy_score(y_true, normalized_predictions)
        ),
        "macro_precision": float(precision),
        "macro_recall": float(recall),
        "macro_f1": float(f1),
        "abstention_count": abstention_count,
        "abstention_rate": abstention_count / total_records,
        "per_class_metrics": {
            label: {
                "precision": float(report[label]["precision"]),
                "recall": float(report[label]["recall"]),
                "f1_score": float(report[label]["f1-score"]),
                "support": int(report[label]["support"]),
            }
            for label in class_labels
        },
        "confusion_matrix": {
            "labels": matrix_labels,
            "values": matrix.tolist(),
        },
    }


def evaluate_business_pipeline(
    descriptions,
    y_true,
    labels=None,
):
    if len(descriptions) != len(y_true):
        raise ValueError(
            "Descriptions and ground-truth labels must have equal length."
        )

    if not descriptions:
        raise ValueError("Evaluation data cannot be empty.")

    predictions = []
    prediction_details = []

    for description in descriptions:
        result = classify_business(description)

        category = result.get("category")

        if result.get("status") != "classified":
            category = None

        predictions.append(category)

        prediction_details.append({
            "description": description,
            "predicted_category": category,
            "confidence": result.get("confidence", 0.0),
            "method": result.get("method"),
            "status": result.get("status"),
            "reason": result.get("reason"),
        })

    metrics = evaluate_business_classification(
        y_true=y_true,
        y_pred=predictions,
        labels=labels,
    )

    return {
        "metrics": metrics,
        "predictions": prediction_details,
    }
