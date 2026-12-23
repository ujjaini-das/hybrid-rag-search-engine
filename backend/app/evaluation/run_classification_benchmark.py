import json
from pathlib import Path

import pandas as pd

from app.evaluation.business_evaluation import evaluate_business_pipeline


def main():
    project_root = Path(__file__).resolve().parents[2]

    dataset_path = (
        project_root
        / "app"
        / "evaluation"
        / "data"
        / "business_classification_eval.csv"
    )

    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")

    dataframe = pd.read_csv(dataset_path)

    required_columns = {"description", "category"}

    if not required_columns.issubset(dataframe.columns):
        raise ValueError("Evaluation dataset is missing required columns.")

    if dataframe.empty:
        raise ValueError("Evaluation dataset is empty.")

    if dataframe[["description", "category"]].isna().any().any():
        raise ValueError("Evaluation dataset contains missing values.")

    result = evaluate_business_pipeline(
        descriptions=dataframe["description"].tolist(),
        y_true=dataframe["category"].tolist(),
        labels=sorted(dataframe["category"].unique().tolist()),
    )

    metrics = result["metrics"]

    report_directory = project_root / "evaluation_reports"
    report_directory.mkdir(parents=True, exist_ok=True)

    report_path = report_directory / "classification_benchmark.json"

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(result, file, indent=4, ensure_ascii=False)

    print("\nCLASSIFICATION BENCHMARK")
    print("=" * 45)
    print(f"Total records: {metrics['total_records']}")
    print(f"Accuracy: {metrics['accuracy']:.4f}")
    print(f"Macro precision: {metrics['macro_precision']:.4f}")
    print(f"Macro recall: {metrics['macro_recall']:.4f}")
    print(f"Macro F1: {metrics['macro_f1']:.4f}")
    print(f"Manual reviews: {metrics['abstention_count']}")
    print(f"Manual review rate: {metrics['abstention_rate']:.4f}")

    print("\nPER-CLASS PERFORMANCE")

    for category, values in metrics["per_class_metrics"].items():
        print(
            f"{category}: "
            f"Precision={values['precision']:.3f}, "
            f"Recall={values['recall']:.3f}, "
            f"F1={values['f1_score']:.3f}"
        )

    print(f"\nReport saved to: {report_path}")


if __name__ == "__main__":
    main()