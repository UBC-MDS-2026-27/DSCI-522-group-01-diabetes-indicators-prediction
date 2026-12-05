"""Fit a BMI-only logistic regression and a baseline dummy classifier.

This script reads the training set saved by 02_clean_validate_split.py. It uses
grid search with 3-fold cross-validation (F1 score) to choose between a standard
and a class-balanced logistic regression, and fits a dummy classifier that always
predicts the most common class as a baseline. It saves:

- both fitted models (.pkl), for 05_model_evaluation.py
- a table with the selected class weighting and its mean cross-validation
  F1 score (.csv), for the report

Examples
--------
Run from the root of the repository, in the container:

    docker compose run --rm analysis-env uv run python scripts/04_model_pipeline.py \
        --training-data data/processed/train.csv \
        --model-to results/models \
        --table-to results/tables/cv_results.csv \
        --seed 522
"""

import pickle
from pathlib import Path

import click
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


@click.command()
@click.option(
    "--training-data",
    type=click.Path(exists=True, dir_okay=False),
    default="data/processed/train.csv",
    show_default=True,
    help="Path to the training data (.csv).",
)
@click.option(
    "--model-to",
    type=click.Path(file_okay=False),
    default="results/models",
    show_default=True,
    help="Folder to save the fitted models in (created if it doesn't exist).",
)
@click.option(
    "--table-to",
    type=click.Path(dir_okay=False),
    default="results/tables/cv_results.csv",
    show_default=True,
    help="Path to save the cross-validation result table (.csv).",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for the logistic regression.",
)
def main(training_data, model_to, table_to, seed):
    """
    Fit the logistic regression and the dummy classifier on the training data.

    \f
    Parameters
    ----------
    training_data : str
        Path to the training data CSV saved by 02_clean_validate_split.py.
    model_to : str
        Folder where logistic_model.pkl and dummy_model.pkl are saved.
    table_to : str
        Path where the cross-validation result table is saved.
    seed : int
        Random seed passed to the logistic regression.

    Returns
    -------
    None
        Saves the two fitted models and the cross-validation table.
    """
    train_df = pd.read_csv(training_data)

    # select BMI as the prediction feature and diabetes as the target
    X_train = train_df[["BMI"]]
    y_train = train_df["Diabetes_binary"]

    # baseline model: always predicts the most common class (no diabetes)
    # used to check that our model does better than simply guessing
    dummy_model = DummyClassifier(strategy="most_frequent")
    dummy_model.fit(X_train, y_train)

    # logistic regression on standardized BMI
    logistic_model = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1000, random_state=seed),
    )

    # compare regular and balanced logistic regression, using F1 score
    # to balance precision and recall
    logistic_search = GridSearchCV(
        estimator=logistic_model,
        param_grid={"logisticregression__class_weight": [None, "balanced"]},
        cv=3,
        scoring="f1",
        n_jobs=-1,
    )
    logistic_search.fit(X_train, y_train)

    # describe the selected class weighting in plain language
    best_weight = logistic_search.best_params_["logisticregression__class_weight"]
    selected = (
        "Class-balanced" if best_weight == "balanced" else "Standard (unweighted)"
    )
    cv_results = pd.DataFrame(
        {
            "Selected model": [selected],
            "Mean cross-validation F1 score": [round(logistic_search.best_score_, 4)],
        }
    )

    # save the fitted models for 05_model_evaluation.py
    model_path = Path(model_to)
    model_path.mkdir(parents=True, exist_ok=True)
    with open(model_path / "dummy_model.pkl", "wb") as f:
        pickle.dump(dummy_model, f)
    with open(model_path / "logistic_model.pkl", "wb") as f:
        pickle.dump(logistic_search.best_estimator_, f)

    # save the cross-validation result for the report
    table_path = Path(table_to)
    table_path.parent.mkdir(parents=True, exist_ok=True)
    cv_results.to_csv(table_path, index=False)

    click.echo(f"Selected model: {selected}")
    click.echo(f"Mean cross-validation F1 score: {logistic_search.best_score_:.4f}")
    click.echo(f"Saved the models to {model_path} and the table to {table_path}")


if __name__ == "__main__":
    main()
