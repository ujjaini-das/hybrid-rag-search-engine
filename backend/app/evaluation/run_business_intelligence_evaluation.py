
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database import models
from app.services.batch_processor import process_structured_file
from app.evaluation.business_evaluation import evaluate_business_pipeline
from app.evaluation.data_quality_evaluation import evaluate_data_quality
from app.evaluation.entity_resolution_evaluation import evaluate_entity_resolution
from app.evaluation.database_pipeline_evaluation import (
    evaluate_database_pipeline,
)
from app.entity_resolution.fuzzy_matcher import match_records


def run_classification_evaluation(project_root):
    dataset_path = (
        project_root
        / "app"
        / "evaluation"
        / "data"
        / "business_classification_eval.csv"
    )

    dataframe = pd.read_csv(dataset_path)

    if dataframe.empty:
        raise ValueError("Classification evaluation dataset is empty.")

    return evaluate_business_pipeline(
        descriptions=dataframe["description"].tolist(),
        y_true=dataframe["category"].tolist(),
        labels=sorted(dataframe["category"].unique().tolist()),
    )


def run_entity_resolution_evaluation():
    pairs = [
        (
            {"name": "ABC Cafe", "address": "Main Road", "phone": "9876543210"},
            {"name": "ABC Cafe Ltd", "address": "Main Road", "phone": "9876543210"},
            1,
        ),
        (
            {"name": "Fresh Bites", "address": "Market Road", "phone": "9876543211"},
            {"name": "Fresh Bites", "address": "Market Road", "phone": "9876543211"},
            1,
        ),
        (
            {"name": "Sweet Corner", "address": "Park Street", "phone": "9876543212"},
            {"name": "Sweet Corner", "address": "Park Street", "phone": "9876543212"},
            1,
        ),
        (
            {"name": "Tech Solutions", "address": "Station Road", "phone": "9876543213"},
            {"name": "Tech Solutions", "address": "Station Road", "phone": "9876543213"},
            1,
        ),
        (
            {"name": "Green Pharmacy", "address": "Lake Road", "phone": "9876543214"},
            {"name": "Green Pharmacy Ltd", "address": "Lake Road", "phone": "9876543214"},
            1,
        ),
        (
            {"name": "City Hospital", "address": "Central Road", "phone": "9876543215"},
            {"name": "City Hospital", "address": "Central Road", "phone": "9876543215"},
            1,
        ),
        (
            {"name": "ABC Cafe", "address": "Main Road", "phone": "9876543210"},
            {"name": "Metro Electronics", "address": "Industrial Road", "phone": "9876543220"},
            0,
        ),
        (
            {"name": "Fresh Bites", "address": "Market Road", "phone": "9876543211"},
            {"name": "Sunrise School", "address": "College Road", "phone": "9876543230"},
            0,
        ),
        (
            {"name": "Sweet Corner", "address": "Park Street", "phone": "9876543212"},
            {"name": "Northside Clinic", "address": "Hill Road", "phone": "9876543240"},
            0,
        ),
        (
            {"name": "Tech Solutions", "address": "Station Road", "phone": "9876543213"},
            {"name": "Royal Furniture", "address": "Garden Road", "phone": "9876543250"},
            0,
        ),
        (
            {"name": "Green Pharmacy", "address": "Lake Road", "phone": "9876543214"},
            {"name": "Ocean Restaurant", "address": "Beach Road", "phone": "9876543260"},
            0,
        ),
        (
            {"name": "City Hospital", "address": "Central Road", "phone": "9876543215"},
            {"name": "Bright Academy", "address": "School Road", "phone": "9876543270"},
            0,
        ),
    ]

    y_true = []
    y_pred = []
    manual_review_count = 0

    for record_a, record_b, actual_match in pairs:
        result = match_records(record_a, record_b)

        if result["decision"] == "manual_review":
            manual_review_count += 1
            raise ValueError(
                "Entity evaluation contains an ambiguous pair. "
                "Review the pair before calculating binary metrics."
            )

        y_true.append(actual_match)
        y_pred.append(
            1 if result["decision"] == "auto_match" else 0
        )

    metrics = evaluate_entity_resolution(y_true, y_pred)

    return {
        "metrics": metrics,
        "manual_review_count": manual_review_count,
        "evaluation_method": "Direct labelled pair evaluation",
    }


def run_data_quality_evaluation():
    dataframe = pd.DataFrame({
        "name": [
            "ABC Cafe",
            "Fresh Bites",
            None,
            "Tech Solutions",
            " ",
            "ABC Cafe",
        ],
        "phone": [
            "9876543210",
            "9876543211",
            "9876543212",
            "invalid",
            "9876543214",
            "9876543210",
        ],
    })

    return evaluate_data_quality(
        dataframe=dataframe,
        ground_truth_invalid_rows=[2, 3, 4],
        required_columns=["name"],
        expected_types={"phone": "integer"},
    )


def run_database_pipeline_evaluation(project_root):
    sample_file = project_root / "sample_data" / "businesses.csv"

    if not sample_file.exists():
        raise FileNotFoundError(
            f"Database evaluation sample file not found: {sample_file}"
        )

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(engine)

    testing_session = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    db = testing_session()

    try:
        batch_id = "consolidated-evaluation-batch"

        batch_summary = process_structured_file(
            db=db,
            file_path=sample_file,
            batch_id=batch_id,
        )

        database_metrics = evaluate_database_pipeline(
            db=db,
            batch_id=batch_id,
            expected_summary=batch_summary,
        )

        return {
            "batch_processing_summary": batch_summary,
            "database_metrics": database_metrics,
            "evaluation_method": "Isolated in-memory SQLite batch evaluation",
        }

    finally:
        db.close()
        engine.dispose()


def main():
    project_root = Path(__file__).resolve().parents[2]

    print("\nRUNNING BUSINESS INTELLIGENCE EVALUATION")
    print("=" * 50)

    classification = run_classification_evaluation(project_root)
    print("Classification evaluation completed.")

    entity_resolution = run_entity_resolution_evaluation()
    print("Entity resolution evaluation completed.")

    data_quality = run_data_quality_evaluation()
    print("Data quality evaluation completed.")

    database_pipeline = run_database_pipeline_evaluation(project_root)
    print("Database and pipeline evaluation completed.")

    report = {
        "project": "Hybrid RAG Search Engine - Business Intelligence Evaluation",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "classification": classification,
        "entity_resolution": entity_resolution,
        "data_quality": data_quality,
        "database_pipeline": database_pipeline,
    }

    report_directory = project_root / "evaluation_reports"
    report_directory.mkdir(parents=True, exist_ok=True)

    report_path = (
        report_directory / "business_intelligence_evaluation.json"
    )

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    classification_metrics = classification["metrics"]
    entity_metrics = entity_resolution["metrics"]
    quality_metrics = data_quality
    database_metrics = database_pipeline["database_metrics"]

    print("\nCLASSIFICATION")
    print("-" * 35)
    print(f"Accuracy: {classification_metrics['accuracy']:.4f}")
    print(f"Macro F1: {classification_metrics['macro_f1']:.4f}")
    print(f"Manual reviews: {classification_metrics['abstention_count']}")

    print("\nENTITY RESOLUTION")
    print("-" * 35)
    print(f"Precision: {entity_metrics['precision']:.4f}")
    print(f"Recall: {entity_metrics['recall']:.4f}")
    print(f"F1 Score: {entity_metrics['f1_score']:.4f}")
    print(f"False matches: {entity_metrics['false_matches']}")

    print("\nDATA QUALITY")
    print("-" * 35)
    print(f"Total records: {quality_metrics['total_records']}")
    print(
        "Invalid detection F1: "
        f"{quality_metrics['invalid_records']['f1_score']:.4f}"
    )
    print(f"Missing values: {quality_metrics['missing_values']['count']}")
    print(f"Duplicate records: {quality_metrics['duplicates']['count']}")

    print("\nDATABASE RECONCILIATION")
    print("-" * 35)
    reconciliation = database_metrics["reconciliation"]
    print(f"Raw records: {reconciliation['raw_records']}")
    print(f"Cleaned records: {reconciliation['cleaned_records']}")
    print(
        "Classification records: "
        f"{reconciliation['classification_records']}"
    )
    print(f"Reconciled: {reconciliation['is_reconciled']}")

    print("\nPIPELINE RELIABILITY")
    print("-" * 35)
    logs = database_metrics["processing_logs"]
    print(f"Total logs: {logs['total']}")
    print(f"Successful logs: {logs['successful']}")
    print(f"Warning logs: {logs['warnings']}")
    print(f"Failed logs: {logs['failed']}")
    print(f"Reliability rate: {logs['reliability_rate']:.4f}")

    print("\nBATCH CONSISTENCY")
    print("-" * 35)
    print(
        "Summary consistent: "
        f"{database_metrics['summary_consistency']['is_consistent']}"
    )

    print("\n" + "=" * 50)
    print("CONSOLIDATED EVALUATION COMPLETED")
    print(f"Report saved to: {report_path}")


if __name__ == "__main__":
    main()
