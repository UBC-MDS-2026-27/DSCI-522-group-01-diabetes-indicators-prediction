"""Clean and split the diabetes health indicators dataset."""

from pathlib import Path

import click
import pandas as pd
from sklearn.model_selection import train_test_split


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
    """
    Clean and split the diabetes dataset into training and test sets.

    Select BMI as the predictor and Diabetes_binary as the target.
    Perform a stratified 80/20 train/test split.

    Parameters
    ----------
    raw_data : str
        Directory containing the raw diabetes dataset.
        Default is "data/raw".
    data_to : str
        Directory where the training and test datasets are saved.
        Default is "data/processed".
    seed : int
        Random seed for reproducibility. Default is 522.

    Returns
    -------
    None
        Saves train.csv and test.csv to the output directory.
    """
    # read the raw dataset
    df = pd.read_csv(
        Path(raw_data) / "cdc_diabetes_health_indicators.csv"
    )

    # TODO Implement data validation... 

    # select the predictor and target columns
    df = df[["BMI", "Diabetes_binary"]]

    # split the dataset
    train_df, test_df = train_test_split(
        df,
        test_size=0.2,
        random_state=seed,
        stratify=df["Diabetes_binary"],
    )

    # create the output directory
    processed_dir = Path(data_to)
    processed_dir.mkdir(parents=True, exist_ok=True)

    # save the training and test datasets
    train_df.to_csv(processed_dir / "train.csv", index=False)
    test_df.to_csv(processed_dir / "test.csv", index=False)

    # display the dataset dimensions
    click.echo(f"Training set: {train_df.shape}")
    click.echo(f"Test set: {test_df.shape}")


if __name__ == "__main__":
    main()