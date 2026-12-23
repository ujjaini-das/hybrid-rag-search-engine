
import pandas as pd
from sqlalchemy.orm import Session

from app.database import repository
from app.entity_resolution.dataset_matcher import resolve_datasets
from app.entity_resolution.normalizer import (
    normalize_name,
    normalize_address,
    normalize_phone,
)


def _clean_value(value):
    if value is None:
        return None

    if pd.isna(value):
        return None

    value = str(value).strip()

    return value if value else None


def _json_value(value):
    if value is None:
        return None

    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        return value.item()

    return value


def _store_dataset(
    db: Session,
    dataframe: pd.DataFrame,
    batch_id: str,
    source_file: str,
    name_field: str,
    address_field: str,
    phone_field: str,
    description_field: str,
):
    stored_records = {}

    for index, row in dataframe.iterrows():
        payload = {
            str(column): _json_value(value)
            for column, value in row.items()
        }

        raw_record = repository.create_raw_record(
            db=db,
            batch_id=batch_id,
            source_file=source_file,
            row_number=len(stored_records) + 1,
            payload=payload,
        )

        name = _clean_value(row.get(name_field))
        address = _clean_value(row.get(address_field))
        phone = _clean_value(row.get(phone_field))
        description = _clean_value(
            row.get(description_field)
        )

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
            validation_status=(
                "valid" if name else "invalid"
            ),
        )

        stored_records[index] = cleaned_record.id

    return stored_records


def resolve_and_store_datasets(
    db: Session,
    dataset_a: pd.DataFrame,
    dataset_b: pd.DataFrame,
    batch_id: str,
    source_a="dataset_a",
    source_b="dataset_b",
    name_field="name",
    address_field="address",
    phone_field="phone",
    description_field="description",
    auto_match_threshold=90,
    review_threshold=70,
):
    if not batch_id or not str(batch_id).strip():
        raise ValueError("batch_id cannot be empty")

    if not isinstance(dataset_a, pd.DataFrame):
        raise TypeError("dataset_a must be a pandas DataFrame")

    if not isinstance(dataset_b, pd.DataFrame):
        raise TypeError("dataset_b must be a pandas DataFrame")

    if dataset_a.empty or dataset_b.empty:
        raise ValueError("Both datasets must contain records")

    try:
        repository.create_processing_log(
            db=db,
            batch_id=batch_id,
            stage="entity_resolution",
            status="started",
            message="Entity resolution started",
            details={
                "dataset_a_records": len(dataset_a),
                "dataset_b_records": len(dataset_b),
            },
        )

        records_a = _store_dataset(
            db=db,
            dataframe=dataset_a,
            batch_id=batch_id,
            source_file=source_a,
            name_field=name_field,
            address_field=address_field,
            phone_field=phone_field,
            description_field=description_field,
        )

        records_b = _store_dataset(
            db=db,
            dataframe=dataset_b,
            batch_id=batch_id,
            source_file=source_b,
            name_field=name_field,
            address_field=address_field,
            phone_field=phone_field,
            description_field=description_field,
        )

        results = resolve_datasets(
            dataset_a=dataset_a,
            dataset_b=dataset_b,
            name_field=name_field,
            address_field=address_field,
            phone_field=phone_field,
            auto_match_threshold=auto_match_threshold,
            review_threshold=review_threshold,
        )

        stored_matches = 0
        stored_reviews = 0

        for _, candidate in results["matched"].iterrows():
            source_index = candidate["dataset_a_index"]
            target_index = candidate["dataset_b_index"]

            repository.create_entity_match(
                db=db,
                source_record_id=records_a[source_index],
                target_record_id=records_b[target_index],
                confidence=float(candidate["confidence"]),
                decision="auto_match",
                method="rapidfuzz",
                conflicts=candidate["conflicts"],
            )

            stored_matches += 1

        for _, candidate in results["manual_review"].iterrows():
            source_index = candidate["dataset_a_index"]
            target_index = candidate["dataset_b_index"]

            repository.create_entity_match(
                db=db,
                source_record_id=records_a[source_index],
                target_record_id=records_b[target_index],
                confidence=float(candidate["confidence"]),
                decision="manual_review",
                method="rapidfuzz",
                conflicts=candidate["conflicts"],
            )

            stored_reviews += 1

        summary = {
            **results["summary"],
            "batch_id": batch_id,
            "stored_matches": stored_matches,
            "stored_manual_reviews": stored_reviews,
            "stored_dataset_a_records": len(records_a),
            "stored_dataset_b_records": len(records_b),
        }

        repository.create_processing_log(
            db=db,
            batch_id=batch_id,
            stage="entity_resolution",
            status="success",
            message="Entity resolution completed",
            details=summary,
        )

        db.commit()

        return {
            **results,
            "summary": summary,
        }

    except Exception:
        db.rollback()
        raise
