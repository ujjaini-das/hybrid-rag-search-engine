
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.models import (
    RawRecord,
    CleanedRecord,
    EntityMatch,
    ClassificationResult,
    ProcessingLog,
)


def _count(db, statement):
    return int(db.scalar(statement) or 0)


def evaluate_database_pipeline(
    db: Session,
    batch_id: str,
    expected_summary: dict | None = None,
):
    if not batch_id or not isinstance(batch_id, str):
        raise ValueError("A valid batch_id is required.")

    raw_count = _count(
        db,
        select(func.count(RawRecord.id)).where(
            RawRecord.batch_id == batch_id
        ),
    )

    cleaned_count = _count(
        db,
        select(func.count(CleanedRecord.id))
        .join(
            RawRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .where(RawRecord.batch_id == batch_id),
    )

    missing_cleaned_count = _count(
        db,
        select(func.count(RawRecord.id))
        .outerjoin(
            CleanedRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .where(
            RawRecord.batch_id == batch_id,
            CleanedRecord.id.is_(None),
        ),
    )

    classification_count = _count(
        db,
        select(func.count(ClassificationResult.id))
        .join(
            CleanedRecord,
            ClassificationResult.cleaned_record_id
            == CleanedRecord.id,
        )
        .join(
            RawRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .where(RawRecord.batch_id == batch_id),
    )

    missing_classification_count = _count(
        db,
        select(func.count(CleanedRecord.id))
        .join(
            RawRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .outerjoin(
            ClassificationResult,
            ClassificationResult.cleaned_record_id
            == CleanedRecord.id,
        )
        .where(
            RawRecord.batch_id == batch_id,
            ClassificationResult.id.is_(None),
        ),
    )

    valid_count = _count(
        db,
        select(func.count(CleanedRecord.id))
        .join(
            RawRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .where(
            RawRecord.batch_id == batch_id,
            CleanedRecord.validation_status == "valid",
        ),
    )

    invalid_count = _count(
        db,
        select(func.count(CleanedRecord.id))
        .join(
            RawRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .where(
            RawRecord.batch_id == batch_id,
            CleanedRecord.validation_status == "invalid",
        ),
    )

    classified_count = _count(
        db,
        select(func.count(ClassificationResult.id))
        .join(
            CleanedRecord,
            ClassificationResult.cleaned_record_id
            == CleanedRecord.id,
        )
        .join(
            RawRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .where(
            RawRecord.batch_id == batch_id,
            ClassificationResult.status == "classified",
        ),
    )

    manual_review_count = _count(
        db,
        select(func.count(ClassificationResult.id))
        .join(
            CleanedRecord,
            ClassificationResult.cleaned_record_id
            == CleanedRecord.id,
        )
        .join(
            RawRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .where(
            RawRecord.batch_id == batch_id,
            ClassificationResult.status != "classified",
        ),
    )

    entity_match_count = _count(
        db,
        select(func.count(EntityMatch.id))
        .join(
            CleanedRecord,
            EntityMatch.source_record_id == CleanedRecord.id,
        )
        .join(
            RawRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .where(RawRecord.batch_id == batch_id),
    )

    auto_match_count = _count(
        db,
        select(func.count(EntityMatch.id))
        .join(
            CleanedRecord,
            EntityMatch.source_record_id == CleanedRecord.id,
        )
        .join(
            RawRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .where(
            RawRecord.batch_id == batch_id,
            EntityMatch.decision == "auto_match",
        ),
    )

    entity_manual_review_count = _count(
        db,
        select(func.count(EntityMatch.id))
        .join(
            CleanedRecord,
            EntityMatch.source_record_id == CleanedRecord.id,
        )
        .join(
            RawRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .where(
            RawRecord.batch_id == batch_id,
            EntityMatch.decision == "manual_review",
        ),
    )

    log_statement = (
        select(
            ProcessingLog.stage,
            ProcessingLog.status,
            func.count(ProcessingLog.id),
        )
        .where(ProcessingLog.batch_id == batch_id)
        .group_by(ProcessingLog.stage, ProcessingLog.status)
    )

    log_rows = db.execute(log_statement).all()

    stage_counts = {}
    status_counts = {
        "success": 0,
        "warning": 0,
        "failed": 0,
        "other": 0,
    }

    for stage, status, count in log_rows:
        stage_counts.setdefault(stage, {})
        stage_counts[stage][status] = int(count)

        normalized_status = str(status).strip().lower()

        if normalized_status in {"success", "warning"}:
            status_counts[normalized_status] += int(count)
        elif normalized_status in {"failed", "failure", "error"}:
            status_counts["failed"] += int(count)
        else:
            status_counts["other"] += int(count)

    total_logs = sum(status_counts.values())
    successful_logs = status_counts["success"]
    warning_logs = status_counts["warning"]
    failed_logs = status_counts["failed"]

    reliability_rate = (
        successful_logs / total_logs
        if total_logs
        else 0.0
    )

    reconciliation = {
        "raw_records": raw_count,
        "cleaned_records": cleaned_count,
        "classification_records": classification_count,
        "missing_cleaned_records": missing_cleaned_count,
        "missing_classification_records": missing_classification_count,
        "is_reconciled": (
            raw_count == cleaned_count
            and missing_cleaned_count == 0
            and missing_classification_count == 0
            and cleaned_count == classification_count
        ),
    }

    statistics = {
        "valid_records": valid_count,
        "invalid_records": invalid_count,
        "classified_records": classified_count,
        "manual_review_records": manual_review_count,
        "entity_matches": entity_match_count,
        "automatic_entity_matches": auto_match_count,
        "entity_manual_reviews": entity_manual_review_count,
    }

    duplicate_count = _count(
        db,
        select(func.count(RawRecord.id)).where(
            RawRecord.batch_id == batch_id
        ),
    )

    if expected_summary is not None:
        expected_to_actual = {
            "total_records": raw_count,
            "processed_records": cleaned_count,
            "valid_records": valid_count,
            "invalid_records": invalid_count,
            "classified_records": classified_count,
            "manual_review_records": manual_review_count,
        }

        summary_mismatches = {
            key: {
                "expected": expected_summary[key],
                "actual": actual,
            }
            for key, actual in expected_to_actual.items()
            if key in expected_summary
            and expected_summary[key] != actual
        }
    else:
        summary_mismatches = {}

    return {
        "batch_id": batch_id,
        "reconciliation": reconciliation,
        "statistics": statistics,
        "processing_logs": {
            "total": total_logs,
            "successful": successful_logs,
            "warnings": warning_logs,
            "failed": failed_logs,
            "other": status_counts["other"],
            "reliability_rate": reliability_rate,
            "stage_counts": stage_counts,
        },
        "summary_consistency": {
            "is_consistent": not summary_mismatches,
            "mismatches": summary_mismatches,
        },
    }
