"""Tests for src/read_raw_csv.py."""

import pandas as pd
import pytest

from src.read_raw_csv import read_raw_csv

# ---------------------------------------------------------------- normal cases


def test_reads_csv_from_path(tmp_path):
    """A Path input returns the expected columns and rows."""
    path = tmp_path / "diabetes.csv"
    path.write_text("BMI,Diabetes_binary\n22,0\n31,1\n", encoding="utf-8")

    result = read_raw_csv(path)

    expected = pd.DataFrame({"BMI": [22, 31], "Diabetes_binary": [0, 1]})
    pd.testing.assert_frame_equal(result, expected)


def test_reads_csv_from_string(tmp_path):
    """A string path reads the CSV and keeps all columns in order."""
    path = tmp_path / "diabetes.csv"
    path.write_text(
        "BMI,HighBP,Diabetes_binary\n24,0,0\n35,1,1\n",
        encoding="utf-8",
    )

    result = read_raw_csv(str(path))

    expected = pd.DataFrame(
        {"BMI": [24, 35], "HighBP": [0, 1], "Diabetes_binary": [0, 1]}
    )
    pd.testing.assert_frame_equal(result, expected)


# ------------------------------------------------------------------ edge cases


def test_keeps_blank_rows(tmp_path):
    """Keep a blank row so script 02 can detect it during validation."""
    path = tmp_path / "diabetes.csv"
    path.write_text("BMI,Diabetes_binary\n22,0\n\n31,1\n", encoding="utf-8")

    result = read_raw_csv(path)

    assert len(result) == 3
    assert result.isna().all(axis=1).tolist() == [False, True, False]


def test_accepts_uppercase_csv_extension(tmp_path):
    """An uppercase .CSV extension is accepted."""
    path = tmp_path / "diabetes.CSV"
    path.write_text("BMI,Diabetes_binary\n22,0\n", encoding="utf-8")

    result = read_raw_csv(path)

    expected = pd.DataFrame({"BMI": [22], "Diabetes_binary": [0]})
    pd.testing.assert_frame_equal(result, expected)


# ----------------------------------------------------------------- error cases


def test_wrong_extension_raises_error(tmp_path):
    """A file with a different extension raises a ValueError."""
    path = tmp_path / "diabetes.txt"
    path.write_text("BMI,Diabetes_binary\n22,0\n", encoding="utf-8")

    with pytest.raises(ValueError, match=r"Expected a \.csv file"):
        read_raw_csv(path)


def test_missing_file_raises_error(tmp_path):
    """A missing CSV raises a ValueError."""
    with pytest.raises(ValueError, match="Could not read CSV"):
        read_raw_csv(tmp_path / "missing.csv")


def test_empty_file_raises_error(tmp_path):
    """A CSV with no header or rows raises a ValueError."""
    path = tmp_path / "empty.csv"
    path.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="Could not read CSV"):
        read_raw_csv(path)


def test_extra_fields_raise_error(tmp_path):
    """Reject rows whose extra field would otherwise become the pandas index."""
    path = tmp_path / "diabetes.csv"
    path.write_text(
        "BMI,Diabetes_binary\nrow-a,22,0\nrow-b,31,1\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="more fields than the header"):
        read_raw_csv(path)
