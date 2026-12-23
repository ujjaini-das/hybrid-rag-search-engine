
from pathlib import Path

import pandas as pd


SUPPORTED_STRUCTURED_FORMATS = {".csv", ".xlsx", ".xls"}


def load_structured_file(file_path):
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    extension = path.suffix.lower()

    if extension not in SUPPORTED_STRUCTURED_FORMATS:
        raise ValueError(
            f"Unsupported file format: {extension}. "
            "Supported formats: CSV, XLSX and XLS."
        )

    if extension == ".csv":
        dataframe = _read_csv(path)
    else:
        dataframe = pd.read_excel(path)

    if dataframe.empty and len(dataframe.columns) == 0:
        raise ValueError("File does not contain a readable table.")

    return {
        "filename": path.name,
        "file_type": extension,
        "source": str(path.resolve()),
        "dataframe": dataframe,
        "row_count": int(len(dataframe)),
        "column_count": int(len(dataframe.columns)),
        "columns": [str(column) for column in dataframe.columns],
    }


def _read_csv(path):
    encodings = ("utf-8-sig", "utf-8", "cp1252", "latin-1")

    for encoding in encodings:
        try:
            return pd.read_csv(path, encoding=encoding)
        except UnicodeDecodeError:
            continue

    raise ValueError(
        f"Could not decode CSV file: {path.name}"
    )
