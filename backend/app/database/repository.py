
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import (
    RawRecord,
    CleanedRecord,
    EntityMatch,
    ClassificationResult,
    ProcessingLog,
)


def create_raw_record(
    db: Session,
    batch_id: str,
    source_file: str,
    row_number: int,
    payload: dict,
):
    record = RawRecord(
        batch_id=batch_id,
        source_file=source_file,
        row_number=row_number,
        payload=payload,
    )

    db.add(record)
    db.flush()

    return record


def create_cleaned_record(
    db: Session,
    raw_record_id: int,
    name=None,
    address=None,
    phone=None,
    description=None,
    normalized_name=None,
    normalized_address=None,
    normalized_phone=None,
    validation_status="pending",
    quality_report=None,
):
    record = CleanedRecord(
        raw_record_id=raw_record_id,
        name=name,
        address=address,
        phone=phone,
        description=description,
        normalized_name=normalized_name,
        normalized_address=normalized_address,
        normalized_phone=normalized_phone,
        validation_status=validation_status,
        quality_report=quality_report,
    )

    db.add(record)
    db.flush()

    return record


def create_entity_match(
    db: Session,
    source_record_id: int,
    target_record_id: int,
    confidence: float,
    decision: str,
    method="rapidfuzz",
    conflicts=None,
):
    if source_record_id == target_record_id:
        raise ValueError("A record cannot match itself")

    if not 0 <= confidence <= 100:
        raise ValueError("Confidence must be between 0 and 100")

    match = EntityMatch(
        source_record_id=source_record_id,
        target_record_id=target_record_id,
        confidence=confidence,
        decision=decision,
        method=method,
        conflicts=conflicts or [],
    )

    db.add(match)
    db.flush()

    return match


def create_classification_result(
    db: Session,
    cleaned_record_id: int,
    category,
    confidence: float,
    method: str,
    status: str,
    matched_keywords=None,
    reason=None,
):
    if not 0 <= confidence <= 100:
        raise ValueError("Confidence must be between 0 and 100")

    result = ClassificationResult(
        cleaned_record_id=cleaned_record_id,
        category=category,
        confidence=confidence,
        method=method,
        status=status,
        matched_keywords=matched_keywords or [],
        reason=reason,
    )

    db.add(result)
    db.flush()

    return result


def create_processing_log(
    db: Session,
    batch_id: str,
    stage: str,
    status: str,
    raw_record_id=None,
    message=None,
    details=None,
):
    log = ProcessingLog(
        batch_id=batch_id,
        raw_record_id=raw_record_id,
        stage=stage,
        status=status,
        message=message,
        details=details,
    )

    db.add(log)
    db.flush()

    return log


def get_raw_record(db: Session, record_id: int):
    return db.get(RawRecord, record_id)


def get_cleaned_record(db: Session, record_id: int):
    return db.get(CleanedRecord, record_id)


def get_records_by_batch(db: Session, batch_id: str):
    statement = (
        select(RawRecord)
        .where(RawRecord.batch_id == batch_id)
        .order_by(RawRecord.id)
    )

    return list(db.scalars(statement).all())


def get_classifications(db: Session, cleaned_record_id: int):
    statement = (
        select(ClassificationResult)
        .where(
            ClassificationResult.cleaned_record_id == cleaned_record_id
        )
        .order_by(ClassificationResult.id)
    )

    return list(db.scalars(statement).all())


def get_processing_logs(db: Session, batch_id: str):
    statement = (
        select(ProcessingLog)
        .where(ProcessingLog.batch_id == batch_id)
        .order_by(ProcessingLog.id)
    )

    return list(db.scalars(statement).all())
