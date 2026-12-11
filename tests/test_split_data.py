"""Tests for src/split_data.py."""

import pandas as pd
import pytest

from src.split_data import split_data

# ---------------------------------------------------------------- normal cases


def test_stratified_split():
    """The function splits the data and preserves class proportions."""
    df = pd.DataFrame(
        {
            "feature1": range(100),
            "feature2": range(1, 101),
            "target": [0] * 80 + [1] * 20,
        }
    )

    train_df, test_df = split_data(df, "target", 0.2, 500)

    assert len(train_df) == 80
    assert len(test_df) == 20

    assert train_df["target"].value_counts(normalize=True).to_dict() == pytest.approx(
        {0: 0.8, 1: 0.2}
    )
    assert test_df["target"].value_counts(normalize=True).to_dict() == pytest.approx(
        {0: 0.8, 1: 0.2}
    )


def test_reproducible_split():
    """Using the same random seed produces identical splits."""
    df = pd.DataFrame(
        {
            "feature1": range(50),
            "feature2": range(50),
            "feature3": range(50),
            "target": [0] * 35 + [1] * 15,
        }
    )

    train_1, test_1 = split_data(df, "target", 0.2, 500)
    train_2, test_2 = split_data(df, "target", 0.2, 500)

    pd.testing.assert_frame_equal(train_1, train_2)
    pd.testing.assert_frame_equal(test_1, test_2)


def test_no_rows_lost_or_repeated():
    """Every row ends up in exactly one of the two sets, with all its columns."""
    df = pd.DataFrame({"BMI": range(20, 60), "target": [0] * 30 + [1] * 10})

    train_df, test_df = split_data(df, "target", 0.25, 500)

    combined = pd.concat([train_df, test_df]).sort_index()
    pd.testing.assert_frame_equal(combined, df)


# ------------------------------------------------------------------ edge cases


def test_smallest_dataset():
    """The smallest dataset, two rows of each class, can still be split."""
    df = pd.DataFrame({"feature": [5, 3, 1, 2], "target": [0, 0, 1, 1]})

    train_df, test_df = split_data(df, "target", 0.5, 500)

    assert len(train_df) == 2
    assert len(test_df) == 2

    assert train_df["target"].nunique() == 2
    assert test_df["target"].nunique() == 2


def test_non_default_target_column():
    """The function works when the target column has a different name."""
    df = pd.DataFrame({"BMI": range(20), "diabetic": [0] * 10 + [1] * 10})

    train_df, test_df = split_data(df, "diabetic", 0.2, 500)

    assert "diabetic" in train_df.columns
    assert "diabetic" in test_df.columns

    assert len(train_df) == 16
    assert len(test_df) == 4


# ----------------------------------------------------------------- error cases


def test_not_a_dataframe_raises_error():
    """Input that is not a pandas DataFrame raises a TypeError."""
    with pytest.raises(TypeError, match="must be a pandas DataFrame"):
        split_data([[20, 0], [30, 1]], "target", 0.2, 500)


def test_empty_dataframe_raises_error():
    """An empty dataframe raises a ValueError."""
    df = pd.DataFrame(columns=["feature", "target"])

    with pytest.raises(ValueError, match="must not be empty"):
        split_data(df, "target", 0.2, 500)


def test_missing_target_column_raises_error():
    """A target column that does not exist raises a ValueError."""
    df = pd.DataFrame({"feature1": range(10), "feature2": range(10)})

    with pytest.raises(ValueError, match="Target column not in dataframe"):
        split_data(df, "target", 0.2, 500)


@pytest.mark.parametrize("test_size", [0, 1.0, -0.2, 1.5])
def test_invalid_test_size_raises_error(test_size):
    """A test size not strictly between 0 and 1 raises a ValueError."""
    df = pd.DataFrame({"feature": range(10), "target": [0] * 3 + [1] * 7})

    with pytest.raises(ValueError, match="must be between 0 and 1"):
        split_data(df, "target", test_size, 500)


def test_missing_target_values_raise_error():
    """Missing values in the target column raise a ValueError."""
    df = pd.DataFrame({"feature": range(6), "target": [0, 1, 1, None, 1, 0]})

    with pytest.raises(ValueError, match="must not contain missing values"):
        split_data(df, "target", 0.5, 500)


def test_invalid_target_labels_raise_error():
    """Target values other than 0 and 1 raise a ValueError."""
    df = pd.DataFrame({"feature": range(8), "target": [0, 1, 0, 1, 0, 1, 2, 1]})

    with pytest.raises(ValueError, match="must only contain 0 and 1"):
        split_data(df, "target", 0.25, 500)


def test_target_with_string_labels_raises_error():
    """Target labels stored as text instead of numbers raise a ValueError."""
    df = pd.DataFrame({"feature": range(10), "target": ["0"] * 5 + ["1"] * 5})

    with pytest.raises(ValueError, match="must only contain 0 and 1"):
        split_data(df, "target", 0.2, 500)


def test_single_class_raises_error():
    """A target column containing only one class raises a ValueError."""
    df = pd.DataFrame({"feature": range(10), "target": [0] * 10})

    with pytest.raises(ValueError, match="must contain both classes"):
        split_data(df, "target", 0.2, 500)


def test_class_with_one_row_raises_error():
    """A class with only one row cannot be stratified and raises a ValueError."""
    df = pd.DataFrame({"feature": range(5), "target": [0, 0, 0, 0, 1]})

    with pytest.raises(ValueError, match="at least 2 rows"):
        split_data(df, "target", 0.4, 500)
