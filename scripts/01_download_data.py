from pathlib import Path
from ucimlrepo import fetch_ucirepo
import pandas as pd

# path to save the raw data
raw_path = Path("../data/raw/cdc_diabetes_health_indicators.csv")

# download the data from the UCI Machine Learning Repository
cdc_diabetes_health_indicators = fetch_ucirepo(id=891)

# combine the features and target into one data frame
df = pd.concat(
    [cdc_diabetes_health_indicators.data.features,
     cdc_diabetes_health_indicators.data.targets],
    axis=1
)

# save raw dataset into data/raw (overwrites any earlier copy)
raw_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(raw_path, index=False)
