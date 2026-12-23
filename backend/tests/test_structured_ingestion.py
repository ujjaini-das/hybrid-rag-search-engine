
import pandas as pd
import pytest

from app.ingestion.structured_loader import load_structured_file
from app.data_quality.data_cleaner import clean_dataframe
from app.data_quality.data_validator import validate_dataframe
from app.data_quality.duplicate_detector import detect_duplicates


def test_load_csv(tmp_path):
    file_path = tmp_path / "records.csv"

    file_path.write_text(
        "Name,Category\nA,Food\nB,Beverage\n",
        encoding="utf-8"
    )

    result = load_structured_file(file_path)

    assert result["row_count"] == 2
    assert result["column_count"] == 2


def test_load_excel(tmp_path):
    file_path = tmp_path / "records.xlsx"

    dataframe = pd.DataFrame({
        "Name": ["Cafe A", "Cafe B"],
        "Category": ["Food", "Beverage"]
    })

    dataframe.to_excel(file_path, index=False)

    result = load_structured_file(file_path)

    assert result["row_count"] == 2
    assert result["column_count"] == 2


def test_reject_unsupported_file(tmp_path):
    file_path = tmp_path / "records.json"
    file_path.write_text('{"a": 1}', encoding="utf-8")

    with pytest.raises(ValueError):
        load_structured_file(file_path)


def test_cleaning_and_duplicate_detection():
    dataframe = pd.DataFrame({
        "Business Name": ["Cafe A", "Cafe A", None],
        "Category ": ["FOOD", "FOOD", "Beverage"]
    })

    cleaned, report = clean_dataframe(dataframe)

    assert list(cleaned.columns) == [
        "business_name",
        "category"
    ]

    assert report["total_missing_values"] == 1
    assert report["duplicate_count"] == 1


def test_category_normalization():
    dataframe = pd.DataFrame({
        "Item": [
            "Chicken Burger",
            "chicken burger",
            "CHKN BURGER"
        ]
    })

    cleaned, _ = clean_dataframe(
        dataframe,
        category_columns=["Item"],
        category_aliases={
            "Item": {
                "chkn burger": "Chicken Burger",
                "chicken burger": "Chicken Burger"
            }
        }
    )

    assert cleaned["item"].tolist() == [
        "Chicken Burger",
        "Chicken Burger",
        "Chicken Burger"
    ]


def test_type_validation():
    dataframe = pd.DataFrame({
        "quantity": ["10", "invalid", None]
    })

    result = validate_dataframe(
        dataframe,
        required_columns=["quantity"],
        expected_types={"quantity": "integer"}
    )

    assert result["is_valid"] is False
    assert result["type_errors"]["quantity"]["invalid_count"] == 1


def test_duplicate_detection_subset():
    dataframe = pd.DataFrame({
        "name": ["Cafe A", "Cafe A", "Cafe B"],
        "city": ["NYC", "NYC", "Boston"]
    })

    result = detect_duplicates(
        dataframe,
        subset=["name", "city"]
    )

    assert result["duplicate_count"] == 1
    assert result["duplicate_indices"] == [1]
