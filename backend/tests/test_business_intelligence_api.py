
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.main as main_module
import app.routes.business_intelligence as business_intelligence

from app.database.base import Base
from app.database.session import get_db
from app.main import app


BACKEND_DIR = Path(__file__).resolve().parents[1]
SAMPLE_DATA_DIR = BACKEND_DIR / "sample_data"


@pytest.fixture
def api_client(monkeypatch):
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

    def override_get_db():
        session = testing_session()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db

    monkeypatch.setattr(
        main_module,
        "initialize_database",
        lambda: None,
    )

    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.pop(get_db, None)
        Base.metadata.drop_all(test_engine)
        test_engine.dispose()


def test_structured_ingestion_and_filename_preservation(api_client):
    sample_file = SAMPLE_DATA_DIR / "businesses.csv"

    with sample_file.open("rb") as file:
        response = api_client.post(
            "/api/business-intelligence/ingest",
            files={
                "file": (
                    "businesses.csv",
                    file,
                    "text/csv",
                )
            },
            data={"batch_id": "api-test-ingestion-001"},
        )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["filename"] == "businesses.csv"
    assert data["result"]["source_file"] == "businesses.csv"
    assert data["result"]["total_records"] == 5
    assert data["result"]["processed_records"] == 5

    records_response = api_client.get(
        "/api/business-intelligence/batches/api-test-ingestion-001/records"
    )

    assert records_response.status_code == 200

    records = records_response.json()["records"]

    assert len(records) == 5
    assert all(
        record["source_file"] == "businesses.csv"
        for record in records
    )


def test_batch_summary_and_pagination(api_client):
    sample_file = SAMPLE_DATA_DIR / "businesses.csv"

    with sample_file.open("rb") as file:
        ingestion_response = api_client.post(
            "/api/business-intelligence/ingest",
            files={
                "file": (
                    "businesses.csv",
                    file,
                    "text/csv",
                )
            },
            data={"batch_id": "api-test-batch-002"},
        )

    assert ingestion_response.status_code == 200

    summary_response = api_client.get(
        "/api/business-intelligence/batches/api-test-batch-002"
    )

    assert summary_response.status_code == 200

    statistics = summary_response.json()["statistics"]

    assert statistics["raw_records"] == 5
    assert statistics["cleaned_records"] == 5
    assert statistics["classification_records"] == 5

    records_response = api_client.get(
        "/api/business-intelligence/batches/api-test-batch-002/records",
        params={"limit": 2, "offset": 1},
    )

    assert records_response.status_code == 200

    records_data = records_response.json()

    assert records_data["total_records"] == 5
    assert records_data["limit"] == 2
    assert records_data["offset"] == 1
    assert len(records_data["records"]) == 2


def test_entity_resolution_upload(api_client):
    dataset_a = SAMPLE_DATA_DIR / "entity_dataset_a.csv"
    dataset_b = SAMPLE_DATA_DIR / "entity_dataset_b.csv"

    with dataset_a.open("rb") as file_a, dataset_b.open("rb") as file_b:
        response = api_client.post(
            "/api/business-intelligence/entity-resolution",
            files={
                "dataset_a": (
                    "entity_dataset_a.csv",
                    file_a,
                    "text/csv",
                ),
                "dataset_b": (
                    "entity_dataset_b.csv",
                    file_b,
                    "text/csv",
                ),
            },
            data={"batch_id": "api-test-entity-003"},
        )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert "summary" in data
    assert "matched" in data
    assert "unmatched" in data
    assert "manual_review" in data


def test_business_intelligence_evaluation(api_client, monkeypatch, tmp_path):
    report_directory = tmp_path / "evaluation_reports"
    report_directory.mkdir()

    expected_report = {
        "project": "Business Intelligence Test",
        "classification": {
            "metrics": {
                "accuracy": 0.9,
            }
        },
    }

    report_file = report_directory / "business_intelligence_evaluation.json"
    report_file.write_text(
        json.dumps(expected_report),
        encoding="utf-8",
    )

    monkeypatch.setattr(
        business_intelligence,
        "PROJECT_ROOT",
        tmp_path,
    )

    response = api_client.get(
        "/api/business-intelligence/evaluation"
    )

    assert response.status_code == 200
    assert response.json() == expected_report


def test_invalid_upload_extension_rejected(api_client):
    response = api_client.post(
        "/api/business-intelligence/ingest",
        files={
            "file": (
                "invalid.txt",
                b"some invalid content",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Only CSV, XLSX and XLS files are supported."
    )


def test_missing_batch_returns_404(api_client):
    response = api_client.get(
        "/api/business-intelligence/batches/nonexistent-batch"
    )

    assert response.status_code == 404
