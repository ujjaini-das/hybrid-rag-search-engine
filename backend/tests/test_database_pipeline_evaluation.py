
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database import repository
from app.evaluation.database_pipeline_evaluation import (
    evaluate_database_pipeline,
)


@pytest.fixture
def db():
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

    session = testing_session()

    yield session

    session.close()
    Base.metadata.drop_all(engine)
    engine.dispose()


def create_sample_batch(db):
    batch_id = "evaluation-test-batch"

    raw_one = repository.create_raw_record(
        db,
        batch_id,
        "sample.csv",
        1,
        {"name": "ABC Cafe"},
    )

    raw_two = repository.create_raw_record(
        db,
        batch_id,
        "sample.csv",
        2,
        {"name": "Fresh Bites"},
    )

    cleaned_one = repository.create_cleaned_record(
        db,
        raw_one.id,
        name="ABC Cafe",
        validation_status="valid",
    )

    cleaned_two = repository.create_cleaned_record(
        db,
        raw_two.id,
        name="Fresh Bites",
        validation_status="invalid",
    )

    repository.create_classification_result(
        db,
        cleaned_one.id,
        "Food",
        95.0,
        "rules",
        "classified",
    )

    repository.create_classification_result(
        db,
        cleaned_two.id,
        None,
        0.0,
        "none",
        "manual_review",
    )

    repository.create_processing_log(
        db,
        batch_id,
        "ingestion",
        "success",
    )

    repository.create_processing_log(
        db,
        batch_id,
        "validation",
        "warning",
    )

    repository.create_processing_log(
        db,
        batch_id,
        "classification",
        "success",
    )

    db.commit()

    return batch_id


def test_database_records_are_reconciled(db):
    batch_id = create_sample_batch(db)

    result = evaluate_database_pipeline(db, batch_id)

    assert result["reconciliation"]["raw_records"] == 2
    assert result["reconciliation"]["cleaned_records"] == 2
    assert result["reconciliation"]["classification_records"] == 2
    assert result["reconciliation"]["missing_cleaned_records"] == 0
    assert result["reconciliation"]["missing_classification_records"] == 0
    assert result["reconciliation"]["is_reconciled"] is True


def test_pipeline_statistics_are_correct(db):
    batch_id = create_sample_batch(db)

    result = evaluate_database_pipeline(db, batch_id)

    statistics = result["statistics"]

    assert statistics["valid_records"] == 1
    assert statistics["invalid_records"] == 1
    assert statistics["classified_records"] == 1
    assert statistics["manual_review_records"] == 1


def test_processing_logs_are_counted(db):
    batch_id = create_sample_batch(db)

    result = evaluate_database_pipeline(db, batch_id)

    logs = result["processing_logs"]

    assert logs["total"] == 3
    assert logs["successful"] == 2
    assert logs["warnings"] == 1
    assert logs["failed"] == 0
    assert logs["reliability_rate"] == pytest.approx(2 / 3)


def test_batch_summary_mismatch_is_detected(db):
    batch_id = create_sample_batch(db)

    expected_summary = {
        "total_records": 3,
        "processed_records": 2,
        "valid_records": 1,
        "invalid_records": 1,
        "classified_records": 1,
        "manual_review_records": 1,
    }

    result = evaluate_database_pipeline(
        db,
        batch_id,
        expected_summary=expected_summary,
    )

    consistency = result["summary_consistency"]

    assert consistency["is_consistent"] is False
    assert "total_records" in consistency["mismatches"]
    assert consistency["mismatches"]["total_records"]["actual"] == 2


def test_empty_batch_returns_zero_counts(db):
    result = evaluate_database_pipeline(db, "missing-batch")

    assert result["reconciliation"]["raw_records"] == 0
    assert result["reconciliation"]["is_reconciled"] is True
    assert result["processing_logs"]["total"] == 0


def test_invalid_batch_id_is_rejected(db):
    with pytest.raises(ValueError):
        evaluate_database_pipeline(db, "")
