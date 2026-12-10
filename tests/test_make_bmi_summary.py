"""Tests for src/make_bmi_summary.py."""

import numpy as np
import pandas as pd
import pytest

from src.make_bmi_summary import make_bmi_summary


@pytest.fixture
def two_status_df():
    """Small data set with two rows for each diabetes status."""
    return pd.DataFrame({"BMI": [22, 24, 31, 35], "Diabetes_binary": [0, 0, 1, 1]})


# ---------------------------------------------------------------- normal cases


def test_summary_values(two_status_df):
    """Count, mean, median and standard deviation are correct for each status."""
    result = make_bmi_summary(two_status_df)

    expected = pd.DataFrame(
        {
            "Diabetes status": ["No diabetes", "Diabetes or prediabetes"],
            "Count": [2, 2],
            "Mean": [23.0, 33.0],
            "Median": [23.0, 33.0],
            "Standard deviation": [1.41, 2.83],
        }
    )
    pd.testing.assert_frame_equal(result, expected)


def test_output_columns_and_labels(two_status_df):
    """The table has the expected columns, in order, with statuses named in full."""
    result = make_bmi_summary(two_status_df)

    assert list(result.columns) == [
        "Diabetes status",
        "Count",
        "Mean",
        "Median",
        "Standard deviation",
    ]
    assert list(result["Diabetes status"]) == ["No diabetes", "Diabetes or prediabetes"]


def test_custom_column_names():
    """The function works with other names for the BMI and status columns."""
    df = pd.DataFrame({"body_mass": [20, 30], "status": [0, 1]})

    result = make_bmi_summary(df, bmi_col="body_mass", target_col="status")

    assert list(result["Count"]) == [1, 1]
    assert list(result["Mean"]) == [20.0, 30.0]


# ------------------------------------------------------------------ edge cases


def test_single_status_single_row():
    """With one status and one row, there is one row of output and the
    standard deviation is NaN."""
    df = pd.DataFrame({"BMI": [30], "Diabetes_binary": [1]})

    result = make_bmi_summary(df)

    assert len(result) == 1
    assert result.loc[0, "Diabetes status"] == "Diabetes or prediabetes"
    assert result.loc[0, "Count"] == 1
    assert np.isnan(result.loc[0, "Standard deviation"])


def test_missing_bmi_is_ignored():
    """A missing BMI value is left out of the count and the statistics."""
    df = pd.DataFrame({"BMI": [20.0, np.nan, 30.0], "Diabetes_binary": [0, 0, 1]})

    result = make_bmi_summary(df)

    assert result.loc[0, "Count"] == 1
    assert result.loc[0, "Mean"] == 20.0


# ----------------------------------------------------------------- error cases


def test_not_a_dataframe():
    """Input that is not a DataFrame raises a TypeError."""
    with pytest.raises(TypeError, match="must be a pandas DataFrame"):
        make_bmi_summary([22, 24, 31, 35])


def test_missing_column():
    """A missing status column raises a KeyError that names the column."""
    df = pd.DataFrame({"BMI": [22, 24]})

    with pytest.raises(KeyError, match="Diabetes_binary"):
        make_bmi_summary(df)


def test_empty_dataframe():
    """A DataFrame with no rows raises a ValueError."""
    df = pd.DataFrame({"BMI": [], "Diabetes_binary": []})

    with pytest.raises(ValueError, match="no rows"):
        make_bmi_summary(df)


def test_non_numeric_bmi():
    """A BMI column that is not numeric raises a TypeError."""
    df = pd.DataFrame({"BMI": ["high", "low"], "Diabetes_binary": [0, 1]})

    with pytest.raises(TypeError, match="must be numeric"):
        make_bmi_summary(df)


def test_unexpected_status_values():
    """Status values other than 0 and 1 raise a ValueError."""
    df = pd.DataFrame({"BMI": [22, 31], "Diabetes_binary": [0, 2]})

    with pytest.raises(ValueError, match="only 0 and 1"):
        make_bmi_summary(df)
        