from pathlib import Path

from app.evaluation.run_business_intelligence_evaluation import (
    run_classification_evaluation,
    run_entity_resolution_evaluation,
    run_data_quality_evaluation,
)


def test_consolidated_classification_evaluation():
    project_root = Path(__file__).resolve().parents[1]

    result = run_classification_evaluation(project_root)

    assert result["metrics"]["total_records"] == 21
    assert "macro_f1" in result["metrics"]
    assert len(result["predictions"]) == 21


def test_consolidated_entity_resolution_evaluation():
    result = run_entity_resolution_evaluation()

    assert result["metrics"]["total_pairs"] == 12
    assert result["metrics"]["precision"] == 1.0
    assert result["metrics"]["recall"] == 1.0
    assert result["metrics"]["f1_score"] == 1.0


def test_consolidated_data_quality_evaluation():
    result = run_data_quality_evaluation()

    assert result["total_records"] == 6
    assert result["invalid_records"]["actual_count"] == 3
    assert result["invalid_records"]["f1_score"] == 1.0
    assert result["duplicates"]["count"] == 1


def test_all_evaluation_sections_have_expected_structure():
    project_root = Path(__file__).resolve().parents[1]

    classification = run_classification_evaluation(project_root)
    entity_resolution = run_entity_resolution_evaluation()
    data_quality = run_data_quality_evaluation()

    assert "metrics" in classification
    assert "predictions" in classification
    assert "metrics" in entity_resolution
    assert "manual_review_count" in entity_resolution
    assert "invalid_records" in data_quality
    assert "duplicates" in data_quality