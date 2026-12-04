import altair as alt
from pathlib import Path

# use only the training data so the test set stays unseen
# .copy() so adding a new column does not change train_df
plot_df = train_df[["BMI", "Diabetes_binary"]].copy() # output from script 2

# The following plot was made using GPT6 for assistance.
plot_df["Diabetes status"] = plot_df["Diabetes_binary"].map({
    0: "No diabetes",
    1: "Diabetes or prediabetes"
})

# Compare BMI distributions
bmi_plot = alt.Chart(plot_df, width=600, height=300).transform_density(
    "BMI",
    groupby=["Diabetes status"]
).mark_area(opacity=0.6).encode(
    x=alt.X("value:Q", title="Body Mass Index (BMI)"),
    y=alt.Y("density:Q", stack=False, title="Density"),
    color=alt.Color("Diabetes status:N")
).properties(
    title="BMI Distribution by Diabetes Status"
)

# save the plot as a png (uses vl-convert) so it renders the same in any output format
figures_dir = Path("../results/figures")
figures_dir.mkdir(parents=True, exist_ok=True)
bmi_plot.save(figures_dir / "bmi_distribution.png", scale_factor=2)


# -------
bmi_summary = (
    train_df.groupby("Diabetes_binary")["BMI"] # output from script 2
    .agg(["count", "mean", "median", "std"])
    .rename(
        index={0: "No diabetes", 1: "Diabetes or prediabetes"},
        columns={"count": "Count", "mean": "Mean", "median": "Median", "std": "Standard deviation"}
    )
    .round(2)
)
bmi_summary.index.name = "Diabetes status"
bmi_summary