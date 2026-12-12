"""Makes a stratified split of the data."""

import pandas as pd
from sklearn.model_selection import train_test_split


def split_data(df, target, test_size, seed):
    """
    Makes a stratified split of the data.

    Takes raw data and performs a stratified split to maintain class ratio
    between positive and negative class. Produces a train dataset and test
    dataset, proportional to each other by the test size.

    Parameters
    ----------
    df : pandas.DataFrame
        Dataframe containing raw data that will be split.
    target : str
        Name of the target variable.
    test_size : float
        The proportion of data allocated to the test set.
    seed : int
        A random seed that allows for reproducible splits.

    Returns
    -------
    train_df : pandas.DataFrame
        The training dataset to be used for model development.
    test_df : pandas.DataFrame
        The test dataset to be used for model evaluation. Must not
        be used in any way until the final model is to be scored.

    Raises
    ------
    TypeError
        If `df` is not a pandas DataFrame.
    ValueError
        If the dataframe is empty, the test size is not a proportion,
        the target column is not within the dataframe, the target
        column has empty values, contains values outside of 0 and 1,
        does not have both classes, or has a class with fewer than
        2 rows.

    Examples
    --------
    >>> train_df, test_df = split_data(raw_data, "Diabetes_binary", 0.2, 522)
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Data must be a pandas DataFrame")

    if df.empty:
        raise ValueError("Dataframe must not be empty")

    if not 0 < test_size < 1:
        raise ValueError("Test size must be between 0 and 1 non-inclusive")

    if target not in df.columns:
        raise ValueError("Target column not in dataframe")

    if df[target].isna().any():
        raise ValueError("Target column must not contain missing values")

    if not df[target].isin([0, 1]).all():
        raise ValueError("Target column must only contain 0 and 1")

    if df[target].nunique() != 2:
        raise ValueError("Target column must contain both classes")

    if df[target].value_counts().min() < 2:
        raise ValueError("Each class must have at least 2 rows to stratify the split")

    train_df, test_df = train_test_split(
        df,
        test_size=test_size,
        random_state=seed,
        stratify=df[target],
    )

    return train_df, test_df
