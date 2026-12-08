import importlib
import pickle

import numpy as np
import pandas as pd
import pytest

script_05 = importlib.import_model("05_model_evaluation")


def test_get_scores_normal():
    """Test that all evaluation metrics are calculated correctly."""
    y_true = [0, 1, 0, 1]
    y_pred = [0, 1, 0, 0]
    y_prob = [0.1, 0.9, 0.2, 0.4]

    scores = get_scores(y_true, y_pred, y_prob)

    assert scores["Accuracy"] == 0.75
    assert scores["Precision"] == 1.0
    assert scores["Recall"] == 0.5
    assert scores["F1 score"] == pytest.approx(0.667, abs=0.001)
    assert scores["ROC AUC"] == 1.0


def test_main_saves_csv_files(tmp_path):
    """Test that main saves the test scores and confusion matrix."""
    test_data = pd.DataFrame({
        "BMI": [20, 25, 30, 35],
        "Diabetes_binary": [0, 0, 1, 1],
    })

    test_file = tmp_path / "test.csv"
    test_data.to_csv(test_file, index=False)

    # Create fitted models
    from sklearn.linear_model import LogisticRegression
    from sklearn.dummy import DummyClassifier

    X = [[20], [25], [30], [35]]
    y = [0, 0, 1, 1]

    logistic_model = LogisticRegression().fit(X, y)
    dummy_model = DummyClassifier(strategy="most_frequent").fit(X, y)

    logistic_file = tmp_path / "logistic.pkl"
    dummy_file = tmp_path / "dummy.pkl"

    with open(logistic_file, "wb") as f:
        pickle.dump(logistic_model, f)

    with open(dummy_file, "wb") as f:
        pickle.dump(dummy_model, f)

    results_dir = tmp_path / "results"

    main.callback(
        str(test_file),
        str(logistic_file),
        str(dummy_file),
        str(results_dir),
    )

    assert (results_dir / "test_scores.csv").exists()
    assert (results_dir / "confusion_matrix.csv").exists()

    scores = pd.read_csv(results_dir / "test_scores.csv", index_col=0)
    assert scores.shape == (2, 5)


def test_get_scores_edge_case_no_positive_predictions():
    """Test that metrics handle cases with no positive predictions."""
    y_true = [0, 1, 0, 1]
    y_pred = [0, 0, 0, 0]
    y_prob = [0.1, 0.2, 0.3, 0.4]

    scores = get_scores(y_true, y_pred, y_prob)

    assert scores["Precision"] == 0.0
    assert scores["Recall"] == 0.0
    assert scores["F1 score"] == 0.0
    assert scores["Accuracy"] == 0.5


def test_get_scores_error_single_class():
    """Test that ROC AUC raises an error when only one class is present."""
    y_true = [0, 0, 0, 0]
    y_pred = [0, 0, 0, 0]
    y_prob = [0.1, 0.2, 0.3, 0.4]

    with pytest.raises(ValueError):
        get_scores(y_true, y_pred, y_prob)