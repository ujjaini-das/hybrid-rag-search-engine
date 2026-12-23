
import json
import tempfile
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.models import (
    RawRecord,
    CleanedRecord,
    ClassificationResult,
    EntityMatch,
)
from app.database.repository import (
    get_processing_logs,
    get_records_by_batch,
)
from app.database.session import get_db
from app.ingestion.structured_loader import (
    SUPPORTED_STRUCTURED_FORMATS,
    load_structured_file,
)
from app.services.batch_processor import process_structured_file
from app.services.entity_resolution_service import (
    resolve_and_store_datasets,
)

router = APIRouter()

MAX_UPLOAD_SIZE = 10 * 1024 * 1024
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _save_upload(upload: UploadFile):
    filename = Path(upload.filename or "").name
    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_STRUCTURED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail="Only CSV, XLSX and XLS files are supported.",
        )

    content = upload.file.read(MAX_UPLOAD_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty.",
        )

    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 10 MB upload limit.",
        )

    temporary_file = tempfile.NamedTemporaryFile(
        mode="wb",
        suffix=extension,
        delete=False,
    )

    try:
        temporary_file.write(content)
        temporary_file.close()
        return Path(temporary_file.name), filename
    except Exception:
        temporary_file.close()
        Path(temporary_file.name).unlink(missing_ok=True)
        raise


def _json_safe(value):
    if value is None:
        return None

    if isinstance(value, dict):
        return {
            str(key): _json_safe(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]

    if hasattr(value, "isoformat"):
        return value.isoformat()

    if hasattr(value, "item"):
        return _json_safe(value.item())

    return value


def _dataframe_records(dataframe):
    if dataframe.empty:
        return []

    return [
        _json_safe(record)
        for record in dataframe.to_dict(orient="records")
    ]


@router.post("/ingest")
def ingest_structured_file(
    file: UploadFile = File(...),
    batch_id: str | None = Form(default=None),
    db: Session = Depends(get_db),
):
    temporary_path = None

    try:
        temporary_path, original_filename = _save_upload(file)

        result = process_structured_file(
            db=db,
            file_path=temporary_path,
            batch_id=batch_id or str(uuid.uuid4()),
            source_filename=original_filename,
        )

        return {
            "success": True,
            "message": "Structured file processed successfully.",
            "filename": original_filename,
            "result": _json_safe(result),
        }

    except HTTPException:
        raise

    except (ValueError, TypeError, FileNotFoundError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Structured file processing failed.",
        ) from error

    finally:
        if temporary_path:
            temporary_path.unlink(missing_ok=True)
        file.file.close()


@router.post("/entity-resolution")
def entity_resolution(
    dataset_a: UploadFile = File(...),
    dataset_b: UploadFile = File(...),
    batch_id: str | None = Form(default=None),
    name_field: str = Form(default="name"),
    address_field: str = Form(default="address"),
    phone_field: str = Form(default="phone"),
    auto_match_threshold: float = Form(default=90),
    review_threshold: float = Form(default=70),
    db: Session = Depends(get_db),
):
    temporary_paths = []

    try:
        if not 0 <= review_threshold <= auto_match_threshold <= 100:
            raise HTTPException(
                status_code=400,
                detail="Thresholds must satisfy 0 <= review <= auto <= 100.",
            )

        path_a, filename_a = _save_upload(dataset_a)
        temporary_paths.append(path_a)

        path_b, filename_b = _save_upload(dataset_b)
        temporary_paths.append(path_b)

        loaded_a = load_structured_file(path_a)
        loaded_b = load_structured_file(path_b)

        current_batch_id = batch_id or str(uuid.uuid4())

        result = resolve_and_store_datasets(
            db=db,
            dataset_a=loaded_a["dataframe"],
            dataset_b=loaded_b["dataframe"],
            batch_id=current_batch_id,
            source_a=filename_a,
            source_b=filename_b,
            name_field=name_field,
            address_field=address_field,
            phone_field=phone_field,
            auto_match_threshold=auto_match_threshold,
            review_threshold=review_threshold,
        )

        return {
            "success": True,
            "message": "Entity resolution completed.",
            "summary": _json_safe(result["summary"]),
            "matched": _dataframe_records(result["matched"]),
            "unmatched": _dataframe_records(result["unmatched"]),
            "manual_review": _dataframe_records(
                result["manual_review"]
            ),
        }

    except HTTPException:
        raise

    except (ValueError, TypeError, FileNotFoundError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Entity resolution failed.",
        ) from error

    finally:
        for path in temporary_paths:
            path.unlink(missing_ok=True)

        dataset_a.file.close()
        dataset_b.file.close()


@router.get("/batches/{batch_id}")
def get_batch_summary(
    batch_id: str,
    db: Session = Depends(get_db),
):
    raw_count = db.scalar(
        select(func.count(RawRecord.id)).where(
            RawRecord.batch_id == batch_id
        )
    ) or 0

    if raw_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Batch not found.",
        )

    cleaned_count = db.scalar(
        select(func.count(CleanedRecord.id))
        .join(
            RawRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .where(RawRecord.batch_id == batch_id)
    ) or 0

    classification_count = db.scalar(
        select(func.count(ClassificationResult.id))
        .join(
            CleanedRecord,
            ClassificationResult.cleaned_record_id
            == CleanedRecord.id,
        )
        .join(
            RawRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .where(RawRecord.batch_id == batch_id)
    ) or 0

    classified_count = db.scalar(
        select(func.count(ClassificationResult.id))
        .join(
            CleanedRecord,
            ClassificationResult.cleaned_record_id
            == CleanedRecord.id,
        )
        .join(
            RawRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .where(
            RawRecord.batch_id == batch_id,
            ClassificationResult.status == "classified",
        )
    ) or 0

    manual_review_count = classification_count - classified_count

    invalid_count = db.scalar(
        select(func.count(CleanedRecord.id))
        .join(
            RawRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .where(
            RawRecord.batch_id == batch_id,
            CleanedRecord.validation_status == "invalid",
        )
    ) or 0

    match_count = db.scalar(
        select(func.count(EntityMatch.id))
        .join(
            CleanedRecord,
            EntityMatch.source_record_id == CleanedRecord.id,
        )
        .join(
            RawRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .where(
            RawRecord.batch_id == batch_id,
            EntityMatch.decision == "auto_match",
        )
    ) or 0

    review_match_count = db.scalar(
        select(func.count(EntityMatch.id))
        .join(
            CleanedRecord,
            EntityMatch.source_record_id == CleanedRecord.id,
        )
        .join(
            RawRecord,
            CleanedRecord.raw_record_id == RawRecord.id,
        )
        .where(
            RawRecord.batch_id == batch_id,
            EntityMatch.decision == "manual_review",
        )
    ) or 0

    logs = get_processing_logs(db, batch_id)

    return {
        "batch_id": batch_id,
        "statistics": {
            "raw_records": raw_count,
            "cleaned_records": cleaned_count,
            "classification_records": classification_count,
            "classified_records": classified_count,
            "manual_review_records": manual_review_count,
            "invalid_records": invalid_count,
            "auto_matches": match_count,
            "entity_manual_reviews": review_match_count,
        },
        "processing_logs": [
            {
                "id": log.id,
                "stage": log.stage,
                "status": log.status,
                "message": log.message,
                "details": _json_safe(log.details),
                "created_at": _json_safe(log.created_at),
            }
            for log in logs
        ],
    }


@router.get("/batches/{batch_id}/records")
def get_batch_records(
    batch_id: str,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    total = db.scalar(
        select(func.count(RawRecord.id)).where(
            RawRecord.batch_id == batch_id
        )
    ) or 0

    if total == 0:
        raise HTTPException(
            status_code=404,
            detail="Batch not found.",
        )

    raw_records = get_records_by_batch(db, batch_id)
    selected_records = raw_records[offset:offset + limit]

    records = []

    for raw_record in selected_records:
        cleaned = raw_record.cleaned_record

        classifications = []

        if cleaned:
            classifications = [
                {
                    "id": item.id,
                    "category": item.category,
                    "confidence": item.confidence,
                    "method": item.method,
                    "status": item.status,
                    "matched_keywords": item.matched_keywords,
                    "reason": item.reason,
                }
                for item in cleaned.classifications
            ]

        records.append({
            "id": raw_record.id,
            "row_number": raw_record.row_number,
            "source_file": raw_record.source_file,
            "raw_data": _json_safe(raw_record.payload),
            "cleaned_data": (
                {
                    "id": cleaned.id,
                    "name": cleaned.name,
                    "address": cleaned.address,
                    "phone": cleaned.phone,
                    "description": cleaned.description,
                    "normalized_name": cleaned.normalized_name,
                    "normalized_address": cleaned.normalized_address,
                    "normalized_phone": cleaned.normalized_phone,
                    "validation_status": cleaned.validation_status,
                    "quality_report": _json_safe(
                        cleaned.quality_report
                    ),
                }
                if cleaned else None
            ),
            "classifications": classifications,
        })

    return {
        "batch_id": batch_id,
        "total_records": total,
        "limit": limit,
        "offset": offset,
        "records": records,
    }


@router.get("/evaluation")
def get_business_intelligence_evaluation():
    report_path = (
        PROJECT_ROOT
        / "evaluation_reports"
        / "business_intelligence_evaluation.json"
    )

    if not report_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Business intelligence evaluation report not found. Run the evaluation first.",
        )

    try:
        with report_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    except json.JSONDecodeError as error:
        raise HTTPException(
            status_code=500,
            detail="Business intelligence evaluation report contains invalid JSON.",
        ) from error
