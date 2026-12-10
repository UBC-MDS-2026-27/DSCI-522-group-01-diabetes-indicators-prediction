"""
Validate, clean and split the diabetes health indicators dataset.

Read the raw CSV saved by 01_download_data.py and validate it with Pandera.
Keep BMI and Diabetes_binary, make a stratified 80/20 train/test split,
check correlations on the training split, and save both sets.

Duplicate responses trigger a warning. All rows are kept because the
survey data has no participant IDs.

Examples
--------
Run from the root of the repository, in the container:

    docker compose run --rm analysis-env \
        uv run python scripts/02_clean_validate_split.py \
        --raw-data data/raw \
        --data-to data/processed \
        --seed 522
"""

import os
import sys
from pathlib import Path

import click
import pandera.pandas as pa
from sklearn.model_selection import train_test_split

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.read_raw_csv import read_raw_csv

FEATURES = ["BMI"]
TARGET = "Diabetes_binary"
MIN_CLASS_SHARE = 0.10
MAX_ABS_CORRELATION = 0.90

RAW_SCHEMA = pa.DataFrameSchema(
    columns={
        "BMI": pa.Column(int, pa.Check.between(10, 100), nullable=False),
        TARGET: pa.Column(int, pa.Check.isin([0, 1]), nullable=False),
    },
    checks=[
        pa.Check(lambda df: not df.empty, error="The dataset has no rows."),
        pa.Check(
            lambda df: not df.isna().all(axis=1).any(),
            error="The dataset contains completely empty rows.",
            ignore_na=False,
        ),
        pa.Check(
            lambda df: not df.duplicated().any(),
            error="Duplicate responses found. Kept all rows because there are no participant IDs.",
            raise_warning=True,
        ),
        pa.Check(
            lambda df: (
                df[TARGET]
                .value_counts(normalize=True)
                .reindex([0, 1], fill_value=0)
                .ge(MIN_CLASS_SHARE)
                .all()
            ),
            error=f"Each diabetes class must account for at least {MIN_CLASS_SHARE:.0%}.",
        ),
    ],
)


def validate_training_correlations(train_df):
    """Check Pearson correlations using only the training split."""
    checks = [
        pa.Check(
            lambda df: (
                df[FEATURES].corrwith(df[TARGET]).abs().le(MAX_ABS_CORRELATION).all()
            ),
            error=f"A training feature–target correlation is undefined or outside ±{MAX_ABS_CORRELATION:.2f}.",
        ),
    ]

    if len(FEATURES) > 1:
        correlations = train_df[FEATURES].corr().abs()
        # this is to exclude counting the feature correlation with itself IF we were to add more features beyond BMI alone
        for feature in FEATURES:
            correlations.loc[feature, feature] = 0
        checks.append(
            pa.Check(
                lambda df: correlations.le(MAX_ABS_CORRELATION).all().all(),
                error=f"A training feature pair has an undefined correlation or one outside ±{MAX_ABS_CORRELATION:.2f}.",
                raise_warning=True,
            )
        )

    pa.DataFrameSchema(checks=checks).validate(train_df)
    if len(FEATURES) == 1:
        click.echo("Feature–feature correlation is not applicable with one predictor.")


@click.command()
@click.option(
    "--raw-data",
    type=click.Path(exists=True, file_okay=False),
    default="data/raw",
    show_default=True,
    help="Directory containing the raw dataset.",
)
@click.option(
    "--data-to",
    type=click.Path(file_okay=False),
    default="data/processed",
    show_default=True,
    help="Directory to save the training and test datasets.",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for the train/test split.",
)
def main(raw_data, data_to, seed):
    """Validate the diabetes dataset and save a stratified 80/20 train/test split."""
    raw_path = Path(raw_data) / "cdc_diabetes_health_indicators.csv"
    try:
        df = read_raw_csv(raw_path)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc

    RAW_SCHEMA.validate(df)
    df = df[[*FEATURES, TARGET]]

    train_df, test_df = train_test_split(
        df,
        test_size=0.2,
        random_state=seed,
        stratify=df[TARGET],
    )
    validate_training_correlations(train_df)

    processed_dir = Path(data_to)
    processed_dir.mkdir(parents=True, exist_ok=True)
    train_df.to_csv(processed_dir / "train.csv", index=False)
    test_df.to_csv(processed_dir / "test.csv", index=False)

    click.echo(f"Training set: {train_df.shape}")
    click.echo(f"Test set: {test_df.shape}")


if __name__ == "__main__":
    main()