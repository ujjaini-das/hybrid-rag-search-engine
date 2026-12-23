
import json
from pathlib import Path

import pandas as pd

from app.entity_resolution.fuzzy_matcher import match_records


def resolve_datasets(
    dataset_a,
    dataset_b,
    name_field="name",
    address_field="address",
    phone_field="phone",
    auto_match_threshold=90,
    review_threshold=70,
):
    if not isinstance(dataset_a, pd.DataFrame):
        raise TypeError("dataset_a must be a pandas DataFrame.")

    if not isinstance(dataset_b, pd.DataFrame):
        raise TypeError("dataset_b must be a pandas DataFrame.")

    if dataset_a.empty or dataset_b.empty:
        raise ValueError("Both datasets must contain records.")

    required_columns = [name_field]

    for field in required_columns:
        if field not in dataset_a.columns or field not in dataset_b.columns:
            raise ValueError(f"Required column '{field}' is missing.")

    if review_threshold > auto_match_threshold:
        raise ValueError(
            "review_threshold cannot exceed auto_match_threshold."
        )

    matched = []
    unmatched = []
    manual_review = []

    candidates = []

    for index_a, row_a in dataset_a.iterrows():
        for index_b, row_b in dataset_b.iterrows():
            try:
                result = match_records(
                    row_a.to_dict(),
                    row_b.to_dict(),
                    name_field=name_field,
                    address_field=address_field,
                    phone_field=phone_field,
                    auto_match_threshold=auto_match_threshold,
                    review_threshold=review_threshold,
                )

                candidates.append({
                    "index_a": index_a,
                    "index_b": index_b,
                    "record_a": row_a.to_dict(),
                    "record_b": row_b.to_dict(),
                    "result": result,
                })

            except ValueError:
                continue

    candidates.sort(
        key=lambda item: item["result"]["confidence"],
        reverse=True,
    )

    best_candidates = {}

    for candidate in candidates:
        index_a = candidate["index_a"]

        if index_a not in best_candidates:
            best_candidates[index_a] = candidate

    sorted_best = sorted(
        best_candidates.values(),
        key=lambda item: item["result"]["confidence"],
        reverse=True,
    )

    assigned_targets = set()

    for candidate in sorted_best:
        index_a = candidate["index_a"]
        index_b = candidate["index_b"]
        record_a = candidate["record_a"]
        record_b = candidate["record_b"]
        result = candidate["result"]

        output = {
            "dataset_a_index": index_a,
            "dataset_b_index": index_b,
            "confidence": result["confidence"],
            "scores": result["scores"],
            "conflicts": result["conflicts"],
            "dataset_a_record": record_a,
            "dataset_b_record": record_b,
        }

        if result["decision"] == "auto_match":
            if index_b in assigned_targets:
                output["reason"] = "Target record already assigned."
                manual_review.append(output)
            else:
                assigned_targets.add(index_b)
                matched.append(output)

        elif result["decision"] == "manual_review":
            output["reason"] = "Candidate requires manual verification."
            manual_review.append(output)

        else:
            unmatched.append({
                "dataset_a_index": index_a,
                "dataset_a_record": record_a,
            })

    summary = {
        "dataset_a_records": len(dataset_a),
        "dataset_b_records": len(dataset_b),
        "matched_records": len(matched),
        "unmatched_records": len(unmatched),
        "manual_review_records": len(manual_review),
        "match_rate": round(
            len(matched) / len(dataset_a) * 100, 2
        ),
    }

    return {
        "matched": pd.DataFrame(matched),
        "unmatched": pd.DataFrame(unmatched),
        "manual_review": pd.DataFrame(manual_review),
        "summary": summary,
    }


def export_resolution_results(results, output_dir):
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    results["matched"].to_csv(
        output_path / "matched_records.csv",
        index=False,
    )

    results["unmatched"].to_csv(
        output_path / "unmatched_records.csv",
        index=False,
    )

    results["manual_review"].to_csv(
        output_path / "manual_review.csv",
        index=False,
    )

    with open(
        output_path / "resolution_summary.json",
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(results["summary"], file, indent=4)

    return output_path
