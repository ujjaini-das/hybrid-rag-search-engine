
import pandas as pd
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database import repository
from app.services import batch_processor


@pytest.fixture
def db():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(test_engine)

    testing_session = sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False,
    )

    session = testing_session()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(test_engine)
        test_engine.dispose()


def test_process_dataframe(db, monkeypatch):
    dataframe = pd.DataFrame(
        [
            {
                "Name": "ABC Cafe",
                "Address": "Main Road",
                "Phone": "9876543210",
                "Description": "Coffee shop serving cappuccino",
            },
            {
                "Name": "XYZ Restaurant",
                "Address": "Market Road",
                "Phone": "9876543211",
                "Description": "Restaurant serving chicken biryani",
            },
        ]
    )

    def fake_classifier(description):
        return {
            "category": "Beverage" if "Coffee" in description else "Food",
            "confidence": 95.0,
            "method": "rule_based",
            "status": "classified",
            "matched_keywords": [],
            "reason": "Test classification",
        }

    monkeypatch.setattr(
        batch_processor,
        "classify_business",
        fake_classifier,
    )

    summary = batch_processor.process_dataframe(
        db=db,
        dataframe=dataframe,
        source_file="businesses.csv",
        batch_id="test-batch-001",
    )

    assert summary["total_records"] == 2
    assert summary["processed_records"] == 2
    assert summary["valid_records"] == 2
    assert summary["invalid_records"] == 0
    assert summary["classified_records"] == 2

    raw_records = repository.get_records_by_batch(
        db,
        "test-batch-001",
    )

    assert len(raw_records) == 2
    assert raw_records[0].payload["Name"] == "ABC Cafe"


def test_missing_required_column(db, monkeypatch):
    dataframe = pd.DataFrame(
        [
            {
                "Address": "Main Road",
                "Description": "Coffee shop",
            }
        ]
    )

    monkeypatch.setattr(
        batch_processor,
        "classify_business",
        lambda description: {
            "category": None,
            "confidence": 0,
            "method": "none",
            "status": "manual_review",
            "matched_keywords": [],
            "reason": "Missing business name",
        },
    )

    summary = batch_processor.process_dataframe(
        db=db,
        dataframe=dataframe,
        source_file="missing_name.csv",
        batch_id="test-batch-002",
    )

    assert summary["total_records"] == 1
    assert summary["invalid_records"] == 1
    assert summary["validation_report"][
        "missing_required_columns"
    ] == ["name"]


def test_empty_dataframe_rejected(db):
    with pytest.raises(ValueError):
        batch_processor.process_dataframe(
            db=db,
            dataframe=pd.DataFrame(),
            source_file="empty.csv",
        )


def test_classification_failure_goes_to_manual_review(
    db,
    monkeypatch,
):
    dataframe = pd.DataFrame(
        [
            {
                "name": "ABC Business",
                "description": "Some business description",
            }
        ]
    )

    def failing_classifier(description):
        raise RuntimeError("Classifier unavailable")

    monkeypatch.setattr(
        batch_processor,
        "classify_business",
        failing_classifier,
    )

    summary = batch_processor.process_dataframe(
        db=db,
        dataframe=dataframe,
        source_file="businesses.csv",
        batch_id="test-batch-003",
    )

    assert summary["processed_records"] == 1
    assert summary["classification_errors"] == 1
    assert summary["manual_review_records"] == 1
