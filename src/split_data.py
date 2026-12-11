""" Makes a stratified split of the data """

import pandas as pd
from sklearn.model_selection import train_test_split

def split_data(df, target, test_size, seed):
    """
    Makes a stratified split of the data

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
    seed : integer
        A random seed that allows for reproducible splits. 

    Returns
    -------
    train_df: pandas.DataFrame
        The training dataset to be used for model development.

    test_df: pandas.DataFrame
        The test dataset to be used for model evaluation. Must not
        be used in any way until the final model is to be scored.

    Raises
    ------
    ValueError
        If the dataframe is empty, the test size is not a proportion,
        the target column is not within the dataframe, the target
        column does not contain either class, the target column 
        has empty values, does not have both classes, or contains
        values outside of 0 and 1.

    Examples
    --------
    >>> train_df, test_df = split_data(df = raw_data, 
    target = "prediction", test_size = 0.2, seed = 500)
    """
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

    train_df, test_df = train_test_split(
        df,
        test_size=test_size,
        random_state=seed,
        stratify=df[target],
    )

    return train_df, test_df