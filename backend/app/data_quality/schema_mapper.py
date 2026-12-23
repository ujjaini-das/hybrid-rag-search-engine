
import re


def standardize_column_names(dataframe):
    cleaned = dataframe.copy()
    used_names = set()
    standardized_names = []

    for index, column in enumerate(cleaned.columns):
        name = str(column).strip().lower()
        name = re.sub(r"[^a-z0-9]+", "_", name)
        name = re.sub(r"_+", "_", name).strip("_")

        if not name:
            name = f"column_{index + 1}"

        candidate = name
        suffix = 2

        while candidate in used_names:
            candidate = f"{name}_{suffix}"
            suffix += 1

        used_names.add(candidate)
        standardized_names.append(candidate)

    cleaned.columns = standardized_names

    return cleaned
