
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database import repository


@pytest.fixture
def db():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(test_engine)

    TestingSession = sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False,
    )

    session = TestingSession()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(test_engine)
        test_engine.dispose()


def create_sample_raw_record(db):
    return repository.create_raw_record(
        db=db,
        batch_id="batch-001",
        source_file="businesses.csv",
        row_number=1,
        payload={
            "name": "ABC Cafe",
            "address": "Main Road",
            "phone": "9876543210",
        },
    )


def test_create_and_retrieve_raw_record(db):
    raw = create_sample_raw_record(db)
    db.commit()

    retrieved = repository.get_raw_record(db, raw.id)

    assert retrieved is not None
    assert retrieved.payload["name"] == "ABC Cafe"
    assert retrieved.batch_id == "batch-001"


def test_create_cleaned_record(db):
    raw = create_sample_raw_record(db)

    cleaned = repository.create_cleaned_record(
        db=db,
        raw_record_id=raw.id,
        name="ABC Cafe",
        address="Main Road",
        phone="9876543210",
        normalized_name="abc cafe",
        validation_status="valid",
    )

    db.commit()

    retrieved = repository.get_cleaned_record(db, cleaned.id)

    assert retrieved.name == "ABC Cafe"
    assert retrieved.normalized_name == "abc cafe"
    assert retrieved.raw_record_id == raw.id


def test_create_classification_result(db):
    raw = create_sample_raw_record(db)

    cleaned = repository.create_cleaned_record(
        db=db,
        raw_record_id=raw.id,
        name="ABC Cafe",
    )

    result = repository.create_classification_result(
        db=db,
        cleaned_record_id=cleaned.id,
        category="Beverage",
        confidence=95.0,
        method="rule_based",
        status="classified",
        matched_keywords=["coffee"],
        reason="Strong rule match",
    )

    db.commit()

    results = repository.get_classifications(db, cleaned.id)

    assert result.id is not None
    assert len(results) == 1
    assert results[0].category == "Beverage"


def test_create_entity_match(db):
    raw_a = create_sample_raw_record(db)

    raw_b = repository.create_raw_record(
        db=db,
        batch_id="batch-001",
        source_file="businesses.csv",
        row_number=2,
        payload={"name": "ABC Coffee"},
    )

    cleaned_a = repository.create_cleaned_record(
        db=db,
        raw_record_id=raw_a.id,
        name="ABC Cafe",
    )

    cleaned_b = repository.create_cleaned_record(
        db=db,
        raw_record_id=raw_b.id,
        name="ABC Coffee",
    )

    match = repository.create_entity_match(
        db=db,
        source_record_id=cleaned_a.id,
        target_record_id=cleaned_b.id,
        confidence=92.5,
        decision="auto_match",
    )

    db.commit()

    assert match.id is not None
    assert match.confidence == 92.5


def test_create_processing_log(db):
    raw = create_sample_raw_record(db)

    repository.create_processing_log(
        db=db,
        batch_id="batch-001",
        raw_record_id=raw.id,
        stage="ingestion",
        status="success",
        message="Record imported",
    )

    db.commit()

    logs = repository.get_processing_logs(db, "batch-001")

    assert len(logs) == 1
    assert logs[0].stage == "ingestion"
    assert logs[0].status == "success"


def test_get_records_by_batch(db):
    create_sample_raw_record(db)

    repository.create_raw_record(
        db=db,
        batch_id="batch-002",
        source_file="other.csv",
        row_number=1,
        payload={"name": "XYZ Store"},
    )

    db.commit()

    records = repository.get_records_by_batch(db, "batch-001")

    assert len(records) == 1
    assert records[0].payload["name"] == "ABC Cafe"


def test_invalid_entity_match_confidence(db):
    raw_a = create_sample_raw_record(db)

    raw_b = repository.create_raw_record(
        db=db,
        batch_id="batch-001",
        source_file="businesses.csv",
        row_number=2,
        payload={"name": "ABC Coffee"},
    )

    cleaned_a = repository.create_cleaned_record(
        db=db,
        raw_record_id=raw_a.id,
    )

    cleaned_b = repository.create_cleaned_record(
        db=db,
        raw_record_id=raw_b.id,
    )

    with pytest.raises(ValueError):
        repository.create_entity_match(
            db=db,
            source_record_id=cleaned_a.id,
            target_record_id=cleaned_b.id,
            confidence=120,
            decision="auto_match",
        )


def test_invalid_classification_confidence(db):
    raw = create_sample_raw_record(db)

    cleaned = repository.create_cleaned_record(
        db=db,
        raw_record_id=raw.id,
    )

    with pytest.raises(ValueError):
        repository.create_classification_result(
            db=db,
            cleaned_record_id=cleaned.id,
            category="Food",
            confidence=-10,
            method="rule_based",
            status="classified",
        )


def test_transaction_rollback(db):
    raw = create_sample_raw_record(db)
    record_id = raw.id

    db.rollback()

    retrieved = repository.get_raw_record(db, record_id)

    assert retrieved is None
