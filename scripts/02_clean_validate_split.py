from pathlib import Path
from sklearn.model_selection import train_test_split, GridSearchCV

# select the target and prediction feature
df = df[["BMI", "Diabetes_binary"]]. # output from script 01

# split data in train and test, stratify is to ensure there are enough examples in both splits
# because most examples are non diabetic
# the split is done before exploring the data so the test set is not used in the BMI plot
train_df, test_df = train_test_split(
    df,
    test_size=0.2,
    random_state=522,
    stratify=df["Diabetes_binary"]
)

# Create processed data directory
processed_dir = Path("../data/processed")
processed_dir.mkdir(parents=True, exist_ok=True)

# save the files and check the df shapes
train_df.to_csv(processed_dir / "train.csv", index=False)
test_df.to_csv(processed_dir / "test.csv", index=False)

print("Training set (rows, columns):", train_df.shape)
print("Test set (rows, columns):", test_df.shape)