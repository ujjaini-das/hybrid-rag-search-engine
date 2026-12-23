
import uuid

import pandas as pd
from sqlalchemy.orm import Session

from app.ingestion.structured_loader import load_structured_file
from app.data_quality.data_cleaner import clean_dataframe
from app.data_quality.data_validator import validate_dataframe
from app.entity_resolution.normalizer import (
    normalize_name,
    normalize_address,
    normalize_phone,
)
from app.classification.classification_pipeline import classify_business
from app.database import repository


def _to_text(value):
    if value is None:
        return None

    if pd.isna(value):
        return None

    value = str(value).strip()

    return value if value else None


def _to_json_value(value):
    if value is None:
        return None

    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        return value.item()

    return value


def _get_row_value(row, column):
    if column not in row.index:
        return None

    return _to_text(row[column])


def process_dataframe(
    db: Session,
    dataframe: pd.DataFrame,
    source_file: str,
    batch_id: str = None,
    required_columns=None,
):
    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("dataframe must be a pandas DataFrame")

    if dataframe.empty:
        raise ValueError("Cannot process an empty dataframe")

    batch_id = batch_id or str(uuid.uuid4())
    required_columns = required_columns or ["name"]

    try:
        raw_records = []

        for row_number, (_, row) in enumerate(
            dataframe.iterrows(),
            start=1,
        ):
            payload = {
                str(column): _to_json_value(value)
                for column, value in row.items()
            }

            raw_record = repository.create_raw_record(
                db=db,
                batch_id=batch_id,
                source_file=source_file,
                row_number=row_number,
                payload=payload,
            )

            raw_records.append(raw_record)

        repository.create_processing_log(
            db=db,
            batch_id=batch_id,
            stage="ingestion",
            status="success",
            message="Structured records imported",
            details={
                "source_file": source_file,
                "row_count": len(raw_records),
            },
        )

        cleaned_dataframe, cleaning_report = clean_dataframe(
            dataframe
        )

        validation_report = validate_dataframe(
            cleaned_dataframe,
            required_columns=required_columns,
        )

        required_columns_present = all(
            column in cleaned_dataframe.columns
            for column in required_columns
        )

        invalid_indices = set(
            validation_report["invalid_row_indices"]
        )

        if required_columns_present:
            for index, row in cleaned_dataframe.iterrows():
                if any(
                    pd.isna(row[column])
                    or not str(row[column]).strip()
                    for column in required_columns
                ):
                    invalid_indices.add(index)

        repository.create_processing_log(
            db=db,
            batch_id=batch_id,
            stage="cleaning",
            status="success",
            message="Data cleaning completed",
            details=cleaning_report,
        )

        repository.create_processing_log(
            db=db,
            batch_id=batch_id,
            stage="validation",
            status=(
                "success"
                if not invalid_indices
                else "warning"
            ),
            message="Data validation completed",
            details={
                "is_valid": len(invalid_indices) == 0,
                "missing_required_columns": (
                    validation_report["missing_required_columns"]
                ),
                "type_errors": validation_report["type_errors"],
                "invalid_row_count": len(invalid_indices),
            },
        )

        processed_count = 0
        valid_count = 0
        invalid_count = 0
        classified_count = 0
        manual_review_count = 0
        classification_errors = 0

        for position, (_, row) in enumerate(
            cleaned_dataframe.iterrows()
        ):
            raw_record = raw_records[position]

            name = _get_row_value(row, "name")
            address = _get_row_value(row, "address")
            phone = _get_row_value(row, "phone")
            description = _get_row_value(row, "description")

            if not description:
                description = name

            validation_status = (
                "invalid"
                if position in invalid_indices
                else "valid"
            )

            if validation_status == "valid":
                valid_count += 1
            else:
                invalid_count += 1

            cleaned_record = repository.create_cleaned_record(
                db=db,
                raw_record_id=raw_record.id,
                name=name,
                address=address,
                phone=phone,
                description=description,
                normalized_name=normalize_name(name),
                normalized_address=normalize_address(address),
                normalized_phone=normalize_phone(phone),
                validation_status=validation_status,
                quality_report={
                    "validation_status": validation_status,
                    "cleaning_report": cleaning_report,
                },
            )

            try:
                classification = classify_business(description)

            except Exception as error:
                classification_errors += 1

                classification = {
                    "category": None,
                    "confidence": 0.0,
                    "method": "none",
                    "status": "manual_review",
                    "matched_keywords": [],
                    "reason": str(error),
                }

            repository.create_classification_result(
                db=db,
                cleaned_record_id=cleaned_record.id,
                category=classification.get("category"),
                confidence=float(
                    classification.get("confidence", 0)
                ),
                method=classification.get("method", "none"),
                status=classification.get(
                    "status",
                    "manual_review",
                ),
                matched_keywords=classification.get(
                    "matched_keywords",
                    [],
                ),
                reason=classification.get("reason"),
            )

            if classification.get("status") == "classified":
                classified_count += 1
            else:
                manual_review_count += 1

            processed_count += 1

        summary = {
            "batch_id": batch_id,
            "source_file": source_file,
            "total_records": len(raw_records),
            "processed_records": processed_count,
            "valid_records": valid_count,
            "invalid_records": invalid_count,
            "classified_records": classified_count,
            "manual_review_records": manual_review_count,
            "classification_errors": classification_errors,
            "duplicate_count": cleaning_report["duplicate_count"],
            "validation_report": validation_report,
            "cleaning_report": cleaning_report,
        }

        repository.create_processing_log(
            db=db,
            batch_id=batch_id,
            stage="batch_processing",
            status="success",
            message="Batch processing completed",
            details=summary,
        )

        db.commit()

        return summary

    except Exception:
        db.rollback()
        raise


def process_structured_file(
    db: Session,
    file_path,
    batch_id: str = None,
    required_columns=None,
    source_filename: str = None,
):
    loaded = load_structured_file(file_path)

    return process_dataframe(
        db=db,
        dataframe=loaded["dataframe"],
        source_file=source_filename or loaded["filename"],
        batch_id=batch_id,
        required_columns=required_columns,
    )