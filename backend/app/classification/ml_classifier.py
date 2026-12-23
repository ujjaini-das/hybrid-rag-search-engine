
import json
from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "data" / "business_training.csv"
MODEL_DIR = BASE_DIR / "models"
MODEL_PATH = MODEL_DIR / "business_classifier.joblib"
METRICS_PATH = MODEL_DIR / "evaluation_metrics.json"


def load_training_data(dataset_path=DATASET_PATH):
    dataset_path = Path(dataset_path)

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Training dataset not found: {dataset_path}"
        )

    df = pd.read_csv(dataset_path)

    required_columns = {"description", "category"}

    if not required_columns.issubset(df.columns):
        raise ValueError(
            "Dataset must contain description and category columns."
        )

    df = df.dropna(subset=["description", "category"]).copy()

    df["description"] = df["description"].astype(str).str.strip()
    df["category"] = df["category"].astype(str).str.strip()

    df = df[
        (df["description"] != "")
        & (df["category"] != "")
    ]

    if df["category"].nunique() < 2:
        raise ValueError(
            "At least two categories are required for training."
        )

    if df["category"].value_counts().min() < 2:
        raise ValueError(
            "Each category must have at least two examples."
        )

    return df


def build_model():
    return Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
                sublinear_tf=True,
                max_features=5000,
            ),
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                class_weight="balanced",
                random_state=42,
            ),
        ),
    ])


def train_classifier(dataset_path=DATASET_PATH):
    df = load_training_data(dataset_path)

    X = df["description"]
    y = df["category"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.30,
        random_state=42,
        stratify=y,
    )

    model = build_model()
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    labels = sorted(y.unique())

    metrics = {
        "dataset_records": len(df),
        "training_records": len(X_train),
        "testing_records": len(X_test),
        "categories": labels,
        "accuracy": round(
            accuracy_score(y_test, predictions), 4
        ),
        "classification_report": classification_report(
            y_test,
            predictions,
            labels=labels,
            output_dict=True,
            zero_division=0,
        ),
        "confusion_matrix": confusion_matrix(
            y_test,
            predictions,
            labels=labels,
        ).tolist(),
        "confusion_matrix_labels": labels,
    }

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, MODEL_PATH)

    with open(
        METRICS_PATH,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(metrics, file, indent=4)

    return model, metrics


def predict_category(description, model=None):
    if not isinstance(description, str) or not description.strip():
        raise ValueError("Description must be a non-empty string.")

    if model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                "Trained model not found. Train the model first."
            )

        model = joblib.load(MODEL_PATH)

    probabilities = model.predict_proba([description])[0]
    classes = model.classes_

    best_index = probabilities.argmax()

    return {
        "category": str(classes[best_index]),
        "confidence": round(
            float(probabilities[best_index]) * 100, 2
        ),
        "method": "machine_learning",
        "status": (
            "classified"
            if probabilities[best_index] >= 0.65
            else "manual_review"
        ),
    }
