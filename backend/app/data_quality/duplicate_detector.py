
def detect_duplicates(dataframe, subset=None):

    if subset is not None:
        missing_columns = [
            column for column in subset
            if column not in dataframe.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Columns not found: {missing_columns}"
            )

    duplicate_mask = dataframe.duplicated(
        subset=subset,
        keep="first"
    )

    return {
        "duplicate_count": int(duplicate_mask.sum()),
        "duplicate_indices": [
            int(index)
            for index in dataframe.index[duplicate_mask]
        ],
        "duplicate_records": dataframe.loc[
            duplicate_mask
        ].copy(),
        "duplicate_mask": duplicate_mask
    }
