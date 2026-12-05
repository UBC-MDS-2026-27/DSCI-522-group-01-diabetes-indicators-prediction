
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


@click.command()
@click.option(
    "--test-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    default="../data/processed",
    help="Path to the test data (.csv).",
)
@click.option(
    "--logistic-model-from",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    default="results",
    help="Path to the fitted logistic regression model (.pickle).",
)
@click.option(
    "--dummy-model-from",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    default="results",
    help="Path to the fitted dummy classifier model (.pickle).",
)
@click.option(
    "--results-to",
    type=click.Path(file_okay=False),
    default="results/figures",
    show_default=True,
    help="Directory to save the results.",
)
def main(test_data, logistic_model_from, dummy_model_from, results_to):
    """Evaluate the fitted diabetes models on the test data."""

    # load the test data from script 02
    test_df = pd.read_csv(test_data)

    # separate the prediction feature and target
    X_test = test_df[["BMI"]]
    y_test = test_df["Diabetes_binary"]

    # load the fitted models saved from script 04
    with open(logistic_model_from, "rb") as f:
        logistic_fit = pickle.load(f)

    with open(dummy_model_from, "rb") as f:
        dummy_fit = pickle.load(f)

    # predict diabetes using the test data
    logistic_pred = logistic_fit.predict(X_test)
    dummy_pred = dummy_fit.predict(X_test)

    # calculate accuracy, precision, recall, F1 score and ROC AUC
    def get_scores(y_true, y_pred, y_prob):
        return {
            "Accuracy": accuracy_score(y_true, y_pred),
            "Precision": precision_score(y_true, y_pred, zero_division=0),
            "Recall": recall_score(y_true, y_pred, zero_division=0),
            "F1 score": f1_score(y_true, y_pred, zero_division=0),
            "ROC AUC": roc_auc_score(y_true, y_prob),
        }

    # predicted probabilities for diabetes
    logistic_prob = logistic_fit.predict_proba(X_test)[:, 1]
    dummy_prob = dummy_fit.predict_proba(X_test)[:, 1]

    # calculate evaluation scores for both models
    score_results = pd.DataFrame(
        [
            get_scores(y_test, dummy_pred, dummy_prob),
            get_scores(y_test, logistic_pred, logistic_prob),
        ],
        index=["Dummy classifier (baseline)", "Logistic regression"],
    )

    # create the confusion matrix for logistic regression
    confusion_matrix = pd.crosstab(
        y_test,
        logistic_pred,
        rownames=["Actual diabetes status"],
        colnames=["Predicted diabetes status"],
    )

    # round the evaluation scores to three decimal places
    score_results = score_results.round(3)

    # name the classes in full for easier interpretation
    status_labels = {
        0: "No diabetes",
        1: "Diabetes or prediabetes",
    }

    confusion_matrix = confusion_matrix.rename(
        index=status_labels,
        columns=status_labels,
    )

    results_path = Path(results_to)
    results_path.mkdir(parents=True, exist_ok=True)

    score_results.to_csv(results_path / "test_scores.csv")

    # save the confusion matrix
    confusion_matrix.to_csv(results_path / "confusion_matrix.csv")


if __name__ == "__main__":
    main()
