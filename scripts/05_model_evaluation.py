"""Evaluate fitted models on the test data and save their performance metrics.

This script reads the test set saved by 02_clean_validate_split.py and the
fitted models saved by 04_model_pipeline.py, then saves:

- a table comparing the test scores of the dummy classifier (baseline) and
  logistic regression (.csv)
- a confusion matrix for the logistic regression, with diabetes status
  labels (.csv)

The evaluation metrics include accuracy, precision, recall, F1 score and
ROC AUC. All scores are rounded to three decimal places.

Examples
--------
Run from the root of the repository, in the container:

    docker compose run --rm analysis-env uv run python scripts/05_model_evaluation.py \
        --test-data data/processed/test.csv \
        --logistic-model-from results/models/logistic_model.pkl \
        --dummy-model-from results/models/dummy_model.pkl \
        --results-to results/tables
"""

import pickle
from pathlib import Path

import click
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

STATUS_LABELS = {0: "No diabetes", 1: "Diabetes or prediabetes"}


def get_scores(y_true, y_pred, y_prob):
    """
    Score a model's test set predictions.

    Parameters
    ----------
    y_true : array-like
        Actual diabetes status (0 or 1).
    y_pred : array-like
        Predicted diabetes status (0 or 1).
    y_prob : array-like
        Predicted probability of diabetes.

    Returns
    -------
    dict
        Accuracy, precision, recall, F1 score and ROC AUC.
    """
    return {
        "Accuracy": accuracy_score(y_true, y_pred),
        "Precision": precision_score(y_true, y_pred, zero_division=0),
        "Recall": recall_score(y_true, y_pred, zero_division=0),
        "F1 score": f1_score(y_true, y_pred, zero_division=0),
        "ROC AUC": roc_auc_score(y_true, y_prob),
    }


@click.command()
@click.option(
    "--test-data",
    type=click.Path(exists=True, dir_okay=False),
    default="data/processed/test.csv",
    show_default=True,
    help="Path to the test data (.csv).",
)
@click.option(
    "--logistic-model-from",
    type=click.Path(exists=True, dir_okay=False),
    default="results/models/logistic_model.pkl",
    show_default=True,
    help="Path to the fitted logistic regression model (.pkl).",
)
@click.option(
    "--dummy-model-from",
    type=click.Path(exists=True, dir_okay=False),
    default="results/models/dummy_model.pkl",
    show_default=True,
    help="Path to the fitted dummy classifier (.pkl).",
)
@click.option(
    "--results-to",
    type=click.Path(file_okay=False),
    default="results/tables",
    show_default=True,
    help="Directory to save the test scores and confusion matrix (.csv).",
)
def main(test_data, logistic_model_from, dummy_model_from, results_to):
    """
    Evaluate the fitted models on the test data and save the results.

    \f
    Parameters
    ----------
    test_data : str
        Path to the test data CSV saved by 02_clean_validate_split.py.
    logistic_model_from : str
        Path to the logistic regression saved by 04_model_pipeline.py.
    dummy_model_from : str
        Path to the dummy classifier saved by 04_model_pipeline.py.
    results_to : str
        Directory where test_scores.csv and confusion_matrix.csv are saved.

    Returns
    -------
    None
        Saves the test scores and the confusion matrix.
    """
    test_df = pd.read_csv(test_data)

    # separate the prediction feature and target
    X_test = test_df[["BMI"]]
    y_test = test_df["Diabetes_binary"]

    # load the fitted models saved by script 04
    with open(logistic_model_from, "rb") as f:
        logistic_fit = pickle.load(f)
    with open(dummy_model_from, "rb") as f:
        dummy_fit = pickle.load(f)

    # predicted classes and probabilities of diabetes
    logistic_pred = logistic_fit.predict(X_test)
    dummy_pred = dummy_fit.predict(X_test)
    logistic_prob = logistic_fit.predict_proba(X_test)[:, 1]
    dummy_prob = dummy_fit.predict_proba(X_test)[:, 1]

    # test set scores for both models, rounded to three decimal places
    score_results = pd.DataFrame(
        [
            get_scores(y_test, dummy_pred, dummy_prob),
            get_scores(y_test, logistic_pred, logistic_prob),
        ],
        index=["Dummy classifier (baseline)", "Logistic regression"],
    ).round(3)

    # confusion matrix of the logistic regression, with the classes named in full
    confusion_matrix = pd.crosstab(
        y_test,
        logistic_pred,
        rownames=["Actual diabetes status"],
        colnames=["Predicted diabetes status"],
    ).rename(index=STATUS_LABELS, columns=STATUS_LABELS)

    results_path = Path(results_to)
    results_path.mkdir(parents=True, exist_ok=True)
    score_results.to_csv(results_path / "test_scores.csv")
    confusion_matrix.to_csv(results_path / "confusion_matrix.csv")

    click.echo(f"Saved test_scores.csv and confusion_matrix.csv to {results_path}")


if __name__ == "__main__":
    main()
