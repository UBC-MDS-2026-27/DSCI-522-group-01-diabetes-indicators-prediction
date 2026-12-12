"""Summarize BMI by diabetes status."""

import pandas as pd

STATUS_LABELS = {0: "No diabetes", 1: "Diabetes or prediabetes"}


def make_bmi_summary(df, bmi_col="BMI", target_col="Diabetes_binary"):
    """
    Summarize BMI by diabetes status.

    Computes the count, mean, median and standard deviation of BMI for
    each diabetes status, with the statuses named in full.

    Parameters
    ----------
    df : pandas.DataFrame
        Data with a numeric BMI column and a diabetes status column coded
        0 (no diabetes) or 1 (diabetes or prediabetes). Missing BMI values
        are ignored.
    bmi_col : str, optional
        Name of the BMI column. Default is "BMI".
    target_col : str, optional
        Name of the diabetes status column. Default is "Diabetes_binary".

    Returns
    -------
    pandas.DataFrame
        One row per diabetes status present in `df`, sorted by status
        code, with the columns "Diabetes status", "Count", "Mean",
        "Median" and "Standard deviation". All statistics except "Count"
        are rounded to 2 decimal places. "Standard deviation" is NaN for a
        status with a single row.

    Raises
    ------
    TypeError
        If `df` is not a pandas DataFrame, or if the BMI column is not
        numeric.
    KeyError
        If `bmi_col` or `target_col` is not a column of `df`.
    ValueError
        If `df` has no rows, or if the diabetes status column contains
        values other than 0 and 1.

    Examples
    --------
    >>> import pandas as pd
    >>> df = pd.DataFrame({"BMI": [22, 24, 31, 35], "Diabetes_binary": [0, 0, 1, 1]})
    >>> make_bmi_summary(df)
               Diabetes status  Count  Mean  Median  Standard deviation
    0              No diabetes      2  23.0    23.0                1.41
    1  Diabetes or prediabetes      2  33.0    33.0                2.83
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError(f"`df` must be a pandas DataFrame, not {type(df).__name__}.")

    missing = [col for col in (bmi_col, target_col) if col not in df.columns]
    if missing:
        raise KeyError(f"`df` is missing the column(s): {', '.join(missing)}.")

    if df.empty:
        raise ValueError("`df` has no rows, so there is nothing to summarize.")

    if not pd.api.types.is_numeric_dtype(df[bmi_col]):
        raise TypeError(f"The BMI column '{bmi_col}' must be numeric.")

    unexpected = set(df[target_col].dropna().unique()) - set(STATUS_LABELS)
    if unexpected or df[target_col].isna().any():
        raise ValueError(
            f"The diabetes status column '{target_col}' must contain only 0 and 1."
        )

    bmi_summary = (
        df.groupby(target_col)[bmi_col]
        .agg(["count", "mean", "median", "std"])
        .rename(
            index=STATUS_LABELS,
            columns={
                "count": "Count",
                "mean": "Mean",
                "median": "Median",
                "std": "Standard deviation",
            },
        )
        .round(2)
    )
    bmi_summary.index.name = "Diabetes status"

    # keep the status labels as a normal column when saved to CSV
    return bmi_summary.reset_index()
