
import pandas as pd
import pytest

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database.models import EntityMatch
from app.services.entity_resolution_service import (
    resolve_and_store_datasets,
)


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


def test_entity_resolution_saves_matches(db):
    dataset_a = pd.DataFrame([
        {
            "name": "ABC Cafe",
            "address": "Main Road",
            "phone": "9876543210",
        },
        {
            "name": "Fresh Bites",
            "address": "Market Road",
            "phone": "9876543211",
        },
    ])

    dataset_b = pd.DataFrame([
        {
            "name": "ABC Cafe Ltd",
            "address": "Main Road",
            "phone": "9876543210",
        },
        {
            "name": "Fresh Bites",
            "address": "Market Road",
            "phone": "9876543211",
        },
    ])

    result = resolve_and_store_datasets(
        db=db,
        dataset_a=dataset_a,
        dataset_b=dataset_b,
        batch_id="entity-test-001",
    )

    assert result["summary"]["matched_records"] == 2
    assert result["summary"]["stored_matches"] == 2

    matches = list(
        db.scalars(select(EntityMatch)).all()
    )

    assert len(matches) == 2
    assert all(
        match.decision == "auto_match"
        for match in matches
    )


def test_entity_resolution_saves_manual_review(db):
    dataset_a = pd.DataFrame([
        {
            "name": "Starbucks New York",
            "address": "Main Street",
            "phone": "1111111111",
        }
    ])

    dataset_b = pd.DataFrame([
        {
            "name": "Starbucks NYC",
            "address": "Main Street",
            "phone": "9999999999",
        }
    ])

    result = resolve_and_store_datasets(
        db=db,
        dataset_a=dataset_a,
        dataset_b=dataset_b,
        batch_id="entity-test-002",
    )

    assert result["summary"]["manual_review_records"] == 1
    assert result["summary"]["stored_manual_reviews"] == 1

    matches = list(
        db.scalars(select(EntityMatch)).all()
    )

    assert len(matches) == 1
    assert matches[0].decision == "manual_review"


def test_entity_resolution_rejects_empty_datasets(db):
    with pytest.raises(ValueError):
        resolve_and_store_datasets(
            db=db,
            dataset_a=pd.DataFrame(),
            dataset_b=pd.DataFrame([
                {"name": "ABC Cafe"}
            ]),
            batch_id="entity-test-003",
        )


def test_entity_resolution_rejects_missing_name(db):
    dataset_a = pd.DataFrame([
        {"address": "Main Road"}
    ])

    dataset_b = pd.DataFrame([
        {"address": "Main Road"}
    ])

    with pytest.raises(ValueError):
        resolve_and_store_datasets(
            db=db,
            dataset_a=dataset_a,
            dataset_b=dataset_b,
            batch_id="entity-test-004",
        )
