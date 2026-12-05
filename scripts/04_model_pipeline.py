
import pickle
import click
import pandas as pd

from pathlib import Path
from sklearn.dummy import DummyClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV



@click.command()
@click.option(
    "--training-data",
    type=click.Path(exists=True, dir_okay=False),
    default="data/processed/train.csv",
    required=True,
    help="Path to the training data (.csv).",
)
@click.option(
    "--model-to",
    type=click.Path(file_okay=False),
    default="results",
    required=True,
    help="Folder to save the fitted model in (created if it doesn't exist).",
)

def train(training_data, model_to):

    # read in training data
    train_df = pd.read_csv(training_data)

    # select BMI as the prediction feature and diabetes as the target
    X_train = train_df[["BMI"]] # output from 02
    y_train = train_df["Diabetes_binary"] # output from 02

    # create the logistic regression model
    logistic_model = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1000)
    )

    # baseline model: always predicts the most common class (no diabetes)
    # used to check that our model does better than simply guessing
    dummy_model = DummyClassifier(strategy="most_frequent")
    dummy_model.fit(X_train, y_train)


    # compare regular and balanced logistic regression
    param_grid_logistic = {
        "logisticregression__class_weight": [None, "balanced"]
    }

    # use F1 score to balance precision and recall
    logistic_search = GridSearchCV(
        estimator=logistic_model,
        param_grid=param_grid_logistic,
        cv=3,
        scoring="f1",
        n_jobs=-1
    )

    # train the model (semicolon hides the model printout)
    logistic_search.fit(X_train, y_train)

    # report the selected class weighting and cross-validation F1 score in plain language
    best_weight = logistic_search.best_params_["logisticregression__class_weight"]
    click.echo(f"Selected model: {'class-balanced' if best_weight == 'balanced' else 'standard (unweighted)'}")
    click.echo(f"Mean cross-validation F1 score: {logistic_search.best_score_:.4f}")

    # initialize paths for saving
    model_path = Path(model_to)
    model_path.mkdir(parents=True, exist_ok=True)

    # save the dummy model
    with open(model_path / "dummy_model.pkl", "wb") as f:
        pickle.dump(dummy_model, f)

    # save the model
    with open(model_path / "logistic_model.pkl", "wb") as f:
        pickle.dump(logistic_search.best_estimator_, f)

if __name__ == "__main__":
    train()