
import pandas as pd


def validate_dataframe(
    dataframe,
    required_columns=None,
    expected_types=None
):
    required_columns = required_columns or []
    expected_types = expected_types or {}

    missing_columns = [
        column
        for column in required_columns
        if column not in dataframe.columns
    ]

    type_errors = {}
    invalid_rows = set()

    for column in missing_columns:
        invalid_rows.update(dataframe.index.tolist())

    for column, expected_type in expected_types.items():

        if column not in dataframe.columns:
            type_errors[column] = {
                "error": "column_missing",
                "expected": str(expected_type)
            }
            continue

        series = dataframe[column].dropna()

        if expected_type in ("integer", int):
            converted = pd.to_numeric(
                series,
                errors="coerce"
            )

            invalid_count = int(converted.isna().sum())

            invalid_count += int(
                ((converted.dropna() % 1) != 0).sum()
            )

        elif expected_type in ("number", float):
            converted = pd.to_numeric(
                series,
                errors="coerce"
            )

            invalid_count = int(converted.isna().sum())

        elif expected_type in ("string", str):
            invalid_count = 0

        elif expected_type in ("boolean", bool):
            allowed = {
                True, False, 0, 1,
                "true", "false", "0", "1"
            }

            invalid_count = int(
                (~series.map(
                    lambda value: value in allowed
                )).sum()
            )

        else:
            raise ValueError(
                f"Unsupported expected type: {expected_type}"
            )

        if invalid_count:
            type_errors[column] = {
                "error": "invalid_values",
                "expected": str(expected_type),
                "invalid_count": invalid_count
            }

            if expected_type in (
                "integer", int, "number", float
            ):
                invalid_mask = (
                    pd.to_numeric(
                        dataframe[column],
                        errors="coerce"
                    ).isna()
                    & dataframe[column].notna()
                )

                invalid_rows.update(
                    dataframe.index[invalid_mask].tolist()
                )

    return {
        "is_valid": (
            not missing_columns and not type_errors
        ),
        "missing_required_columns": missing_columns,
        "type_errors": type_errors,
        "invalid_row_indices": sorted(invalid_rows)
    }
