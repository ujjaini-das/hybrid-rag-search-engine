
import pandas as pd

from app.data_quality.duplicate_detector import detect_duplicates
from app.data_quality.schema_mapper import standardize_column_names


def clean_dataframe(
    dataframe,
    category_columns=None,
    category_aliases=None
):
    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError(
            "dataframe must be a pandas DataFrame"
        )

    category_columns = category_columns or []
    category_aliases = category_aliases or {}

    original = dataframe.copy()

    cleaned = standardize_column_names(dataframe)

    missing_report = {
        str(column): int(cleaned[column].isna().sum())
        for column in cleaned.columns
    }

    for column in category_columns:

        normalized_column = str(column).strip().lower()

        normalized_column = "_".join(
            normalized_column.replace("-", " ").split()
        )

        if normalized_column not in cleaned.columns:
            raise ValueError(
                f"Category column '{column}' not found."
            )

        aliases = category_aliases.get(column, {})

        aliases_normalized = {
            str(key).strip().casefold(): value
            for key, value in aliases.items()
        }

        cleaned[normalized_column] = (
            cleaned[normalized_column].map(
                lambda value: _normalize_category(
                    value,
                    aliases_normalized
                )
            )
        )

    duplicate_info = detect_duplicates(cleaned)

    report = {
        "original_row_count": int(len(original)),
        "cleaned_row_count": int(len(cleaned)),
        "column_count": int(len(cleaned.columns)),
        "missing_values": missing_report,
        "total_missing_values": int(
            cleaned.isna().sum().sum()
        ),
        "duplicate_count": duplicate_info["duplicate_count"],
        "duplicate_indices": duplicate_info["duplicate_indices"],
        "standardized_columns": list(cleaned.columns)
    }

    return cleaned, report


def _normalize_category(value, aliases):

    if pd.isna(value):
        return value

    normalized = " ".join(
        str(value).strip().split()
    )

    return aliases.get(
        normalized.casefold(),
        normalized.title()
    )
