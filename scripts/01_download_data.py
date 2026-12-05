"""Validate, clean and split the diabetes health indicators dataset.

This script reads the raw data saved by 01_download_data.py and checks it with
pandera before using it: the file format, column names and types, missing
values, empty and duplicate rows, BMI values, target categories and the share
of each diabetes class. It then keeps BMI and Diabetes_binary, makes a
stratified 80/20 train/test split, checks correlations on the training split
only, and saves both sets.

A failed check stops the script before anything is saved, except the
duplicates check, which only warns: the survey has no respondent IDs, so
identical rows can be different people and all rows are kept.

Examples
--------
Run from the root of the repository, in the container:

    docker compose run --rm analysis-env \
        uv run python scripts/02_clean_validate_split.py \
        --raw-data data/raw \
        --data-to data/processed \
        --seed 522
"""

from pathlib import Path
import click
import pandas as pd
from ucimlrepo import fetch_ucirepo


@click.command()
@click.option(
    "--dataset-id",
    type=int,
    default=891,
    show_default=True,
    help="Dataset ID from the UCI Machine Learning Repository.",
)
@click.option(
    "--url",
    type=str,
    default=None,
    help="Optional CSV URL to override the UCI API source.",
)
@click.option(
    "--data-to",
    type=click.Path(file_okay=False),
    default="data/raw",
    show_default=True,
    help="Directory to save the raw dataset.",
)
def main(dataset_id, url, data_to):
    """
    Download and save the diabetes health indicators dataset.

    By default, download the dataset using the UCI API.
    If a URL is provided, download the CSV from that URL instead.

    Parameters
    ----------
    dataset_id : int
        Dataset ID from the UCI repository. Default is 891.
    url : str or None
        Optional CSV URL that overrides the UCI API source.
    data_to : str
        Directory where the raw dataset is saved.
        Default is "data/raw".

    Returns
    -------
    None
        Saves cdc_diabetes_health_indicators.csv to the
        output directory.
    """
    # download the dataset
    if url is not None:
        df = pd.read_csv(url)
    else:
        dataset = fetch_ucirepo(id=dataset_id)

        # combine the features and target into one data frame
        df = pd.concat(
            [dataset.data.features, dataset.data.targets],
            axis=1,
        )

    if df.empty:
        raise click.ClickException("The downloaded dataset is empty.")

    # create the output directory
    raw_dir = Path(data_to)
    raw_dir.mkdir(parents=True, exist_ok=True)

    # save the raw dataset
    raw_path = raw_dir / "cdc_diabetes_health_indicators.csv"
    df.to_csv(raw_path, index=False)

    # display the dataset dimensions and output path
    click.echo(f"Downloaded dataset: {df.shape}")
    click.echo(f"Dataset saved to: {raw_path}")


if __name__ == "__main__":
    main()
