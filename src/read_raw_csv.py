"""Read the raw diabetes dataset from a CSV file."""

from pathlib import Path

import pandas as pd


def read_raw_csv(path):
    """
    Read the raw diabetes dataset from a CSV file.

    Keep blank rows so the data validation step can detect them.

    Parameters
    ----------
    path : str or pathlib.Path
        Path to the raw CSV file.

    Returns
    -------
    pandas.DataFrame
        Data read from the CSV, including blank rows.

    Raises
    ------
    ValueError
        If the path lacks a .csv extension, the file cannot be read as
        a CSV, or pandas infers an index from extra fields in the rows.
    """
    path = Path(path)

    if path.suffix.lower() != ".csv":
        raise ValueError(f"Expected a .csv file: {path}")

    try:
        df = pd.read_csv(path, skip_blank_lines=False)
    except (
        OSError,
        UnicodeError,
        pd.errors.ParserError,
        pd.errors.EmptyDataError,
    ) as exc:
        raise ValueError(f"Could not read CSV {path}: {exc}") from exc

    if not isinstance(df.index, pd.RangeIndex):
        raise ValueError(f"CSV rows contain more fields than the header: {path}")

    return df
