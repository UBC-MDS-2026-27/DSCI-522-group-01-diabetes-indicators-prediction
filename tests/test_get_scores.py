"""Tests for src/get_scores.py."""

import numpy as np
import pandas as pd
import pytest

from src.get_scores import get_scores

# ---------------------------------------------------------------- normal cases


def test_scores_mixed_predictions():
    """All five scores are correct for a mix of right and wrong predictions."""
    scores = get_scores([0, 1, 0, 1], [0, 1, 0, 0], [0.1, 0.9, 0.2, 0.4])

    assert scores["Accuracy"] == 0.75
    assert scores["Precision"] == 1.0
    assert scores["Recall"] == 0.5
    assert scores["F1 score"] == pytest.approx(0.667, abs=0.001)
    assert scores["ROC AUC"] == 1.0


def test_scores_perfect_predictions():
    """Perfect predictions give a score of 1 for every metric."""
    scores = get_scores([0, 0, 1, 1], [0, 0, 1, 1], [0.1, 0.2, 0.8, 0.9])

    assert scores == {
        "Accuracy": 1.0,
        "Precision": 1.0,
        "Recall": 1.0,
        "F1 score": 1.0,
        "ROC AUC": 1.0,
    }


def test_accepts_pandas_and_numpy_inputs():
    """The function gives the same scores for lists, pandas Series and
    numpy arrays."""
    y_true, y_pred, y_prob = [0, 1, 1, 0], [0, 1, 0, 0], [0.2, 0.7, 0.4, 0.3]

    from_lists = get_scores(y_true, y_pred, y_prob)
    from_pandas = get_scores(pd.Series(y_true), pd.Series(y_pred), pd.Series(y_prob))
    from_numpy = get_scores(np.array(y_true), np.array(y_pred), np.array(y_prob))

    assert from_lists == from_pandas == from_numpy
    assert list(from_lists) == [
        "Accuracy",
        "Precision",
        "Recall",
        "F1 score",
        "ROC AUC",
    ]


# ------------------------------------------------------------------ edge cases


def test_no_positive_predictions():
    """When no positive cases are predicted, precision, recall and F1 score
    are 0 instead of an error."""
    scores = get_scores([0, 1, 0, 1], [0, 0, 0, 0], [0.1, 0.2, 0.3, 0.4])

    assert scores["Precision"] == 0.0
    assert scores["Recall"] == 0.0
    assert scores["F1 score"] == 0.0
    assert scores["Accuracy"] == 0.5


def test_smallest_valid_input():
    """Two observations, one of each class, are enough to compute every score."""
    scores = get_scores([0, 1], [0, 1], [0.3, 0.6])

    assert scores["Accuracy"] == 1.0
    assert scores["ROC AUC"] == 1.0


# ----------------------------------------------------------------- error cases


def test_single_class_raises_error():
    """With only one class in `y_true`, ROC AUC is undefined, so it raises a
    ValueError."""
    with pytest.raises(ValueError, match="both classes"):
        get_scores([0, 0, 0, 0], [0, 0, 0, 0], [0.1, 0.2, 0.3, 0.4])


def test_different_lengths_raise_error():
    """Inputs of different lengths raise a ValueError."""
    with pytest.raises(ValueError, match="same length"):
        get_scores([0, 1, 0], [0, 1], [0.1, 0.9, 0.2])


def test_empty_inputs_raise_error():
    """Empty inputs raise a ValueError."""
    with pytest.raises(ValueError, match="empty"):
        get_scores([], [], [])


def test_labels_other_than_0_and_1_raise_error():
    """Class labels other than 0 and 1 raise a ValueError."""
    with pytest.raises(ValueError, match="only 0 and 1"):
        get_scores([0, 1, 2], [0, 1, 1], [0.1, 0.9, 0.8])


def test_probabilities_outside_0_to_1_raise_error():
    """Probabilities below 0 or above 1 raise a ValueError."""
    with pytest.raises(ValueError, match="between 0 and 1"):
        get_scores([0, 1], [0, 1], [0.2, 1.5])
