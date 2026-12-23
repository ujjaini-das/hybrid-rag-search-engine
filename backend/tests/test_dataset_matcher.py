
import pandas as pd

from app.entity_resolution.dataset_matcher import (
    resolve_datasets,
    export_resolution_results,
)


def test_dataset_matching():
    dataset_a = pd.DataFrame([
        {
            "name": "McDonald's Ltd",
            "address": "Park Street Kolkata",
            "phone": "9876543210",
        },
        {
            "name": "Starbucks Coffee",
            "address": "Salt Lake Kolkata",
            "phone": "9876543211",
        },
        {
            "name": "Dominos Pizza",
            "address": "New Town Kolkata",
            "phone": "9876543212",
        },
    ])

    dataset_b = pd.DataFrame([
        {
            "name": "McDonalds Limited",
            "address": "Park St Kolkata",
            "phone": "9876543210",
        },
        {
            "name": "Starbucks Coffee",
            "address": "Salt Lake Kolkata",
            "phone": "9876543211",
        },
        {
            "name": "KFC",
            "address": "Howrah",
            "phone": "9876543213",
        },
    ])

    results = resolve_datasets(dataset_a, dataset_b)

    assert len(results["matched"]) == 2
    assert len(results["unmatched"]) == 1
    assert results["summary"]["dataset_a_records"] == 3


def test_export_results(tmp_path):
    dataset_a = pd.DataFrame([
        {
            "name": "McDonald's Ltd",
            "address": "Park Street Kolkata",
            "phone": "9876543210",
        }
    ])

    dataset_b = pd.DataFrame([
        {
            "name": "McDonalds Limited",
            "address": "Park St Kolkata",
            "phone": "9876543210",
        }
    ])

    results = resolve_datasets(dataset_a, dataset_b)
    output_path = export_resolution_results(results, tmp_path)

    assert (output_path / "matched_records.csv").exists()
    assert (output_path / "unmatched_records.csv").exists()
    assert (output_path / "manual_review.csv").exists()
    assert (output_path / "resolution_summary.json").exists()


def test_missing_name_column():
    dataset_a = pd.DataFrame([{"business": "ABC"}])
    dataset_b = pd.DataFrame([{"business": "ABC"}])

    try:
        resolve_datasets(dataset_a, dataset_b)
        assert False
    except ValueError:
        assert True
