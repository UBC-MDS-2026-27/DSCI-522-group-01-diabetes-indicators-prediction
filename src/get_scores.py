"""Score a binary classifier's predictions."""

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def get_scores(y_true, y_pred, y_prob):
    """
    Score a binary classifier's predictions.

    Computes accuracy, precision, recall and F1 score from the predicted
    classes, and ROC AUC from the predicted probabilities. When the model
    predicts no positive cases, precision, recall and F1 score are 0
    instead of undefined.

    Parameters
    ----------
    y_true : array-like
        Actual classes, coded 0 (no diabetes) or 1 (diabetes or
        prediabetes). Must contain both classes.
    y_pred : array-like
        Predicted classes, coded 0 or 1, in the same order as `y_true`.
    y_prob : array-like
        Predicted probabilities of class 1, between 0 and 1, in the same
        order as `y_true`.

    Returns
    -------
    dict
        The scores as floats, with the keys "Accuracy", "Precision",
        "Recall", "F1 score" and "ROC AUC".

    Raises
    ------
    ValueError
        If the inputs are empty or have different lengths; if `y_true` or
        `y_pred` contain values other than 0 and 1; if `y_prob` contains
        values outside 0 to 1; or if `y_true` contains only one class, so
        ROC AUC is undefined.

    Examples
    --------
    >>> scores = get_scores([0, 1, 0, 1], [0, 1, 0, 0], [0.1, 0.9, 0.2, 0.4])
    >>> scores["Accuracy"], scores["Recall"], round(scores["F1 score"], 3)
    (0.75, 0.5, 0.667)
    """
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    y_prob = np.asarray(y_prob, dtype=float)

    if len(y_true) == 0:
        raise ValueError("The inputs are empty, so there is nothing to score.")

    if not len(y_true) == len(y_pred) == len(y_prob):
        raise ValueError(
            "`y_true`, `y_pred` and `y_prob` must have the same length, "
            f"not {len(y_true)}, {len(y_pred)} and {len(y_prob)}."
        )

    for name, values in (("y_true", y_true), ("y_pred", y_pred)):
        if not np.isin(values, [0, 1]).all():
            raise ValueError(f"`{name}` must contain only 0 and 1.")

    if not ((y_prob >= 0) & (y_prob <= 1)).all():
        raise ValueError("`y_prob` must contain probabilities between 0 and 1.")

    if len(np.unique(y_true)) < 2:
        raise ValueError(
            "`y_true` must contain both classes (0 and 1); "
            "ROC AUC is undefined with only one class."
        )

    return {
        "Accuracy": float(accuracy_score(y_true, y_pred)),
        "Precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "Recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "F1 score": float(f1_score(y_true, y_pred, zero_division=0)),
        "ROC AUC": float(roc_auc_score(y_true, y_prob)),
    }
