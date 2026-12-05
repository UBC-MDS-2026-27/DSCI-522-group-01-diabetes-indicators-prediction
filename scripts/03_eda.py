"""
Validate the raw data, split it, and save the training and test sets.

Parameters
----------
raw_data : str
    Directory containing cdc_diabetes_health_indicators.csv.
    Default is "data/raw".
data_to : str
    Directory where train.csv and test.csv are saved.
    Default is "data/processed".
seed : int
    Random seed for the stratified 80/20 train/test split.
    Default is 522.

Returns
-------
None
    Saves train.csv and test.csv (BMI and Diabetes_binary) to
    `data_to`.

Raises
------
click.ClickException
    if the raw file cannot be read as a CSV, or a row has more fields
    than the header.
pandera.errors.SchemaError
    If the data fail a validation check.
"""

from pathlib import Path

import altair as alt
import click
import pandas as pd

STATUS_LABELS = {0: "No diabetes", 1: "Diabetes or prediabetes"}


def make_bmi_plot(train_df):
    """
    Make a density plot comparing BMI between diabetes statuses.

    Parameters
    ----------
    train_df : pandas.DataFrame
        Training data with the columns ``BMI`` and ``Diabetes_binary``
        (0 = no diabetes, 1 = diabetes or prediabetes).

    Returns
    -------
    altair.Chart
        Overlapping density areas of BMI, one per diabetes status.
    """
    # .copy() so adding a new column does not change train_df
    plot_df = train_df[["BMI", "Diabetes_binary"]].copy()
    plot_df["Diabetes status"] = plot_df["Diabetes_binary"].map(STATUS_LABELS)

    # The following plot was made using GPT6 for assistance.
    return (
        alt.Chart(plot_df, width=600, height=300)
        .transform_density("BMI", groupby=["Diabetes status"])
        .mark_area(opacity=0.6)
        .encode(
            x=alt.X("value:Q", title="Body Mass Index (BMI)"),
            y=alt.Y("density:Q", stack=False, title="Density"),
            color=alt.Color("Diabetes status:N"),
        )
        .properties(title="BMI Distribution by Diabetes Status")
    )


def make_bmi_summary(train_df):
    """
    Summarize BMI by diabetes status.

    Parameters
    ----------
    train_df : pandas.DataFrame
        Training data with the columns ``BMI`` and ``Diabetes_binary``
        (0 = no diabetes, 1 = diabetes or prediabetes).

    Returns
    -------
    pandas.DataFrame
        One row per diabetes status, with the columns ``Diabetes status``,
        ``Count``, ``Mean``, ``Median`` and ``Standard deviation``
        (rounded to 2 decimals).
    """
    bmi_summary = (
        train_df.groupby("Diabetes_binary")["BMI"]
        .agg(["count", "mean", "median", "std"])
        .rename(
            index=STATUS_LABELS,
            columns={
                "count": "Count",
                "mean": "Mean",
                "median": "Median",
                "std": "Standard deviation",
            },
        )
        .round(2)
    )
    bmi_summary.index.name = "Diabetes status"
    # keep the status labels as a normal column when saved to CSV
    return bmi_summary.reset_index()


@click.command()
@click.option(
    "--train-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the training data CSV (from 02_clean_validate_split.py).",
)
@click.option(
    "--plot-to",
    type=click.Path(dir_okay=False),
    required=True,
    help="Path to save the BMI density plot (.png), e.g. results/figures/bmi_distribution.png.",
)
@click.option(
    "--table-to",
    type=click.Path(dir_okay=False),
    required=True,
    help="Path to save the BMI summary table (.csv), e.g. results/tables/bmi_summary.csv.",
)
def main(train_data, plot_to, table_to):
    """
    Save a BMI density plot and a BMI summary table from the training data.

    \f
    Parameters
    ----------
    train_data : str
        Path to the training data CSV saved by 02_clean_validate_split.py.
    plot_to : str
        Path to save the BMI density plot (.png).
    table_to : str
        Path to save the BMI summary table (.csv).

    Returns
    -------
    None
        Writes the plot and the table to the given paths.
    """
    train_df = pd.read_csv(train_data)

    # the training set has over 200,000 rows, more than Altair's default limit
    # of 5,000; vegafusion computes the density before the chart is drawn
    alt.data_transformers.enable("vegafusion")

    plot_to = Path(plot_to)
    plot_to.parent.mkdir(parents=True, exist_ok=True)
    # save as a png (uses vl-convert) so it renders the same in any output format
    make_bmi_plot(train_df).save(plot_to, scale_factor=2)

    table_to = Path(table_to)
    table_to.parent.mkdir(parents=True, exist_ok=True)
    make_bmi_summary(train_df).to_csv(table_to, index=False)

    click.echo(f"Saved the plot to {plot_to} and the table to {table_to}")


if __name__ == "__main__":
    main()
