"""
Validate, clean and split the diabetes health indicators dataset.

Read the raw CSV saved by 01_download_data.py and validate it with Pandera.
Keep BMI and Diabetes_binary, make a stratified 80/20 train/test split,
check correlations on the training split, and save both sets.

The rows are checked first, so an empty dataset or a completely empty row
stops the script with its own message. The columns and the other checks
are then run together, so every failed check is reported at once.
Any failed check stops the script with an error that names the check.

Duplicate responses only trigger a warning. All rows are kept because the
survey data has no participant IDs, so identical answers can come from
different people.

Examples
--------
Run from the root of the repository, in the container:

    docker compose run --rm analysis-env \
        uv run python scripts/02_clean_validate_split.py \
        --raw-data data/raw/cdc_diabetes_health_indicators.csv \
        --data-to data/processed \
        --seed 522
"""

import os
import sys
from pathlib import Path

import click
import pandera.pandas as pa

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.read_raw_csv import read_raw_csv
from src.split_data import split_data

FEATURES = ["BMI"]
TARGET = "Diabetes_binary"
MIN_CLASS_SHARE = 0.10
MAX_ABS_CORRELATION = 0.90

# Checked first, before the columns: a completely empty row makes the BMI
# column fail its type and missing-value checks, which would otherwise stop
# the script before this check could report the empty row.
ROW_SCHEMA = pa.DataFrameSchema(
    checks=[
        pa.Check(lambda df: not df.empty, error="The dataset has no rows."),
        pa.Check(
            lambda df: not df.isna().all(axis=1).any(),
            error="The dataset contains completely empty rows.",
            ignore_na=False,
        ),
    ],
)

RAW_SCHEMA = pa.DataFrameSchema(
    columns={
        "BMI": pa.Column(int, pa.Check.between(10, 100), nullable=False),
        TARGET: pa.Column(int, pa.Check.isin([0, 1]), nullable=False),
    },
    checks=[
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
            )
        )

    pa.DataFrameSchema(checks=checks).validate(train_df)
    if len(FEATURES) == 1:
        click.echo("Feature–feature correlation is not applicable with one predictor.")


@click.command()
@click.option(
    "--raw-data",
    type=click.Path(exists=True, dir_okay=False),
    default="data/raw/cdc_diabetes_health_indicators.csv",
    show_default=True,
    help="Path to the raw dataset, a CSV file.",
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
    try:
        df = read_raw_csv(raw_data)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc

    try:
        ROW_SCHEMA.validate(df)
        RAW_SCHEMA.validate(df, lazy=True)
    except (pa.errors.SchemaError, pa.errors.SchemaErrors) as exc:
        raise click.ClickException(f"Data validation failed:\n{exc}") from exc
    df = df[[*FEATURES, TARGET]]

    train_df, test_df = split_data(df, target=TARGET, test_size=0.2, seed=seed)
    try:
        validate_training_correlations(train_df)
    except pa.errors.SchemaError as exc:
        raise click.ClickException(f"Data validation failed:\n{exc}") from exc

    processed_dir = Path(data_to)
    processed_dir.mkdir(parents=True, exist_ok=True)
    train_df.to_csv(processed_dir / "train.csv", index=False)
    test_df.to_csv(processed_dir / "test.csv", index=False)

    click.echo(f"Training set: {train_df.shape}")
    click.echo(f"Test set: {test_df.shape}")


if __name__ == "__main__":
    main()
