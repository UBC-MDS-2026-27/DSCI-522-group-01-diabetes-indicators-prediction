# Diabetes Indicator Prediction 

**Authors:** Alejandro Gutierrez, Barry Siu, Michael Chan, & Migs Dimayacyac

## About

# Summary

```{python}
#| echo: false
# values for the summary, read from the tables the scripts saved
logistic = test_scores.loc["Logistic regression"]
diabetes = "Diabetes or prediabetes"
n_test = int(confusion_matrix.to_numpy().sum())
n_total_text = Markdown(f"{int(bmi_summary['Count'].sum()) + n_test:,}")
n_diabetes_test_text = Markdown(f"{int(confusion_matrix.loc[diabetes].sum()):,}")
n_found_text = Markdown(f"{int(confusion_matrix.loc[diabetes, diabetes]):,}")
summary_recall_text = Markdown(f"{logistic['Recall']:.1%}")
summary_precision_text = Markdown(f"{logistic['Precision']:.1%}")
summary_f1_text = Markdown(f"{logistic['F1 score']:.3f}")
summary_auc_text = Markdown(f"{logistic['ROC AUC']:.3f}")
```

In this project, we asked whether body mass index (BMI) alone can predict whether a U.S. adult has diabetes or prediabetes. We used the Centers for Disease Control and Prevention (CDC) Diabetes Health Indicators data set, which contains `{python} n_total_text` responses to the 2015 Behavioral Risk Factor Surveillance System (BRFSS) survey, and trained a class-balanced logistic regression model with BMI as its only predictor. On the test set, the model identified `{python} n_found_text` of the `{python} n_diabetes_test_text` respondents with diabetes or prediabetes, a recall of `{python} summary_recall_text`, whereas a baseline that always predicts "no diabetes" identified none. However, only `{python} summary_precision_text` of the respondents the model flagged actually had diabetes or prediabetes, giving an F1 score of `{python} summary_f1_text`, and its ROC AUC of `{python} summary_auc_text` shows that it ranks respondents only moderately better than chance (0.5). These results show that higher BMI is associated with diabetes, which supports its role as a risk factor, but that BMI on its own cannot reliably separate people with and without diabetes, so a BMI-only model is not suitable for screening or diagnosis. Its main limitations are that BMI was self-reported, that prediabetes and diabetes were grouped together, and that the data describe U.S. adults rather than Canadians. Adding other known risk factors and validating the model on Canadian data are natural next steps.

### Data

The data set used in this project is the CDC Diabetes Health Indicators data set, which contains health care statistics and lifestyle survey responses from U.S. adults along with their diabetes status. The data were originally collected by the Centers for Disease Control and Prevention through the Behavioral Risk Factor Surveillance System (BRFSS), an annual health-related telephone survey (Centers for Disease Control and Prevention 2015). The version we use is a cleaned subset of the 2015 BRFSS survey prepared by Alex Teboul (Teboul 2021). It was sourced from the UCI Machine Learning Repository ("CDC Diabetes Health Indicators" 2017) and can be found [here](https://archive.ics.uci.edu/dataset/891/cdc+diabetes+health+indicators).

Each row in the data set represents one survey respondent, giving 253,680 rows and 21 features with no missing values. The target variable, `Diabetes_binary`, indicates whether the respondent has no diabetes (0) or prediabetes or diabetes (1). The features include chronic health conditions (e.g., high blood pressure, high cholesterol, heart disease), lifestyle factors (e.g., BMI, smoking, physical activity, fruit and vegetable consumption), health care access, self-rated physical and mental health, and demographic information (sex, age group, education and income).

(Note: Claude AI helped generate this description of how the data were curated and made publicly available)

## Report

The final report is published on GitHub Pages at <https://ubc-mds-2026-27.github.io/DSCI-522-group-01-diabetes-indicators-prediction/>.

## Usage 

Our analysis should run inside a Docker container, ensuring everyone uses the same software and package versions. The image is published on Docker Hub at [Docker dsci-522-group-01-diabetes-indicators-prediction](https://hub.docker.com/r/agutzz/dsci-522-group-01-diabetes-indicators-prediction/)

### Setup

Prior to running this project, install [Docker](https://www.docker.com/get-started/). Every step below uses Docker, so before you run any of the commands, open Docker Desktop and wait until it shows that the Docker engine is running. Docker Desktop needs to stay open the whole time you are running the analysis. Then clone this repository and move into it:

```bash
git clone https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction
cd DSCI-522-group-01-diabetes-indicators-prediction
```

Make sure you run the following commands in the root of this repository.

### 1. Make an ssh key

You will need to make an ssh key if you do not have one yet, run the command below and press enter at each question:

```bash
ssh-keygen -t ed25519
```

Without this ssh key, Docker will automatically make a folder named `~/.ssh/id_ed25519.pub` instead, and connecting to the container over ssh will continually fail until you delete that folder and make an ssh key.

### 2. Download the image:

```bash
docker compose pull
```

### 3. Run the analysis

The analysis is split into five scripts in the `scripts/` folder. Run them in this order, because each script reads the files that an earlier one wrote. Each command is one line, so it works in any terminal on Mac, Windows and Linux. Because of `--rm`, the container is removed by itself when a command finishes, so there is nothing to stop afterwards.

Every command first prints two lines from Docker, such as `Container dsci-522-...-run-... Creating` and `Container dsci-522-...-run-... Created`. These are normal and mean that Docker is starting the container. Below each command, we show what the script prints after those lines when it runs successfully.

First, download the raw data from the UCI Machine Learning Repository (you need an internet connection). This saves `cdc_diabetes_health_indicators.csv` in `data/raw/`:

```bash
docker compose run --rm analysis-env uv run python scripts/01_download_data.py --dataset-id 891 --data-to data/raw
```

Expected output:

```
Downloaded dataset: (253680, 22)
Dataset saved to: data/raw/cdc_diabetes_health_indicators.csv
```

Next, validate the raw data and split them into training and test sets. This saves `train.csv` and `test.csv` in `data/processed/`:

```bash
docker compose run --rm analysis-env uv run python scripts/02_clean_validate_split.py --raw-data data/raw --data-to data/processed --seed 522
```

Expected output:

```
Feature–feature correlation is not applicable with one predictor.
Training set: (202944, 2)
Test set: (50736, 2)
```

This script also prints a warning that contains "Duplicate responses found. Kept all rows because there are no participant IDs." This warning is expected and is not a problem. About 9.5% of the survey responses are identical to another response, but the data set has no respondent IDs, so identical rows can come from different people, and we keep all of them on purpose. The message about feature–feature correlation is also expected, because our model uses BMI as its only predictor, so there are no pairs of features to compare. Any other check that fails stops the script with an error that names the failed check, and the training and test sets are not saved. In that case, do not run the remaining scripts; the raw data have changed or are damaged, and running script 01 again to download a fresh copy is a good first step.

Then make the figure and the summary table for the exploratory data analysis, using the training data only:

```bash
docker compose run --rm analysis-env uv run python scripts/03_eda.py --train-data data/processed/train.csv --plot-to results/figures/bmi_distribution.png --table-to results/tables/bmi_summary.csv
```

Expected output:

```
Saved the plot to results/figures/bmi_distribution.png and the table to results/tables/bmi_summary.csv
```

After that, use cross-validation to choose between a standard and a class-balanced logistic regression, and fit it and the baseline dummy classifier on the training data. This saves both models in `results/models/` and the cross-validation result in `results/tables/`. This step can take up to a minute:

```bash
docker compose run --rm analysis-env uv run python scripts/04_model_pipeline.py --training-data data/processed/train.csv --model-to results/models --table-to results/tables/cv_results.csv --seed 522
```

Expected output:

```
Selected model: Class-balanced
Mean cross-validation F1 score: 0.3332
Saved the models to results/models and the table to results/tables/cv_results.csv
```

Finally, evaluate both models on the test data. This saves the test set scores and the confusion matrix in `results/tables/`:

```bash
docker compose run --rm analysis-env uv run python scripts/05_model_evaluation.py --test-data data/processed/test.csv --logistic-model-from results/models/logistic_model.pkl --dummy-model-from results/models/dummy_model.pkl --results-to results/tables
```

Expected output:

```
Saved test_scores.csv and confusion_matrix.csv to results/tables
```

Because the train/test split and the models use a fixed random seed, you should get exactly the numbers shown above every time. To see what each argument of a script does, run the script with `--help`, for example `docker compose run --rm analysis-env uv run python scripts/03_eda.py --help`.

### 4. Render the report

Once all five scripts have finished, render the report:

```bash
docker compose run --rm analysis-env uv run quarto render
```

The report does not run the analysis itself. It reads the figure in `results/figures/` and the tables in `results/tables/` that the scripts saved, so you need to run the scripts first; otherwise rendering stops with an error saying that a file was not found. Quarto prints its progress while it renders, and finishes with a line that starts with `Output created:`. The rendered report is written to `docs/index.html`, replacing the version in this repository. Open that file in a web browser to read the report. If everything ran correctly, the report shows the BMI figure and three tables, and the "Interpreting the results" section reports an accuracy of 67.6%, an F1 score of 0.336 and a recall of 58.8% for the logistic regression model.

If you see an error such as "Cannot connect to the Docker daemon", Docker Desktop is not running. Open it, wait until the Docker engine is running, and run the command again.

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md) if you would like to change the analysis, add a package, or update our published report.

## Dependencies

- [Docker](https://www.docker.com/)
- The image is built from the [`Dockerfile`](Dockerfile) within this repository. It will install Quarto, uv, and Python with packages listed in [`pyproject.toml`](pyproject.toml)(exact versions are locked in [`uv.lock`](uv.lock)).


## AI use statement

Generative AI tools were used in parts of this project. Wherever generative AI contributed to the report or code, we added a note at that location stating where it was used and which AI tool generated the content (for example, "Claude AI helped generate this description…" or a code comment noting AI assistance). All AI-generated content was reviewed, edited, and verified by the authors, who take full responsibility for the final report. All contributors followed the UBC Master of Data Science (MDS) policies on the use of generative AI.

## License

This project uses the
[CDC Diabetes Health Indicators](https://archive.ics.uci.edu/dataset/891/cdc+diabetes+health+indicators)
dataset from the UCI Machine Learning Repository
(https://doi.org/10.24432/C53919),
originally derived from the CDC's 2015 Behavioral Risk Factor Surveillance System (BRFSS)
and cleaned by Alex Teboul
([Kaggle](https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset)).
The dataset is released under the
[CC0 1.0 Universal (Public Domain)](https://creativecommons.org/publicdomain/zero/1.0/) license.

## References

American Diabetes Association Professional Practice Committee for Diabetes. 2026. "2. Diagnosis and Classification of Diabetes: Standards of Care in Diabetes—2026." *Diabetes Care* 49 (Supplement 1): S27–S49. https://doi.org/10.2337/dc26-S002.

Antar, S. A., N. A. Ashour, M. Sharaky, M. Khattab, N. A. Ashour, R. T. Zaid, E. J. Roh, A. Elkamhawy, and A. A. Al-Karmalawy. 2023. "Diabetes Mellitus: Classification, Mediators, and Complications; A Gate to Identify Potential Targets for the Development of New Effective Treatments." *Biomedicine & Pharmacotherapy* 168: 115734. https://doi.org/10.1016/j.biopha.2023.115734.

"CDC Diabetes Health Indicators." 2017. UCI Machine Learning Repository. https://doi.org/10.24432/C53919.

Centers for Disease Control and Prevention. 2015. "Behavioral Risk Factor Surveillance System Survey Data, 2015." U.S. Department of Health and Human Services, Centers for Disease Control and Prevention. https://www.cdc.gov/brfss/annual_data/annual_2015.html.

Chadha, C., A. G. Pittas, C. W. Lary, W. C. Knowler, R. Chatterjee, L. S. Phillips, V. R. Aroda, et al. 2020. "Reproducibility of a Prediabetes Classification in a Contemporary Population." *Metabolism Open* 6: 100031. https://doi.org/10.1016/j.metop.2020.100031.

Connor Gorber, S., M. Shields, M. S. Tremblay, and I. McDowell. 2008. "The Feasibility of Establishing Correction Factors to Adjust Self-Reported Estimates of Obesity." *Health Reports* 19 (3): 71–82.

Diabetes Canada. n.d. "Diabetes in Canada." Diabetes Canada. https://www.diabetes.ca/what-is-diabetes/diabetes-in-canada.

Ismail, Leila, Huned Materwala, and Juma Al Kaabi. 2021. "Association of Risk Factors with Type 2 Diabetes: A Systematic Review." *Computational and Structural Biotechnology Journal* 19: 1759–1785. https://doi.org/10.1016/j.csbj.2021.03.003.

Lasser, Karen E., David U. Himmelstein, and Steffie Woolhandler. 2006. "Access to Care, Health Status, and Health Disparities in the United States and Canada: Results of a Cross-National Population-Based Survey." *American Journal of Public Health* 96 (7): 1300–1307. https://doi.org/10.2105/AJPH.2004.059402.

Morton, Jedidiah I., Peter A. Lazzarini, Kevan R. Polkinghorne, Bendix Carstensen, Dianna J. Magliano, and Jonathan E. Shaw. 2022. "The Association of Attained Age, Age at Diagnosis, and Duration of Type 2 Diabetes with the Long-Term Risk for Major Diabetes-Related Complications." *Diabetes Research and Clinical Practice* 190: 110022. https://doi.org/10.1016/j.diabres.2022.110022.

Parker, Emily D., Janice Lin, Troy Mahoney, Nwanneamaka Ume, Grace Yang, Robert A. Gabbay, Nuha A. ElSayed, and Raveendhara R. Bannuru. 2024. "Economic Costs of Diabetes in the U.S. in 2022." *Diabetes Care* 47 (1): 26–43. https://doi.org/10.2337/dci23-0085.

Public Health Agency of Canada. 2023. "Snapshot of Diabetes in Canada, 2023." Government of Canada. https://www.canada.ca/en/public-health/services/publications/diseases-conditions/snapshot-diabetes-canada-2023.html.

Public Health Agency of Canada. 2025. "Diabetes in Canada: An Interactive Report on Key Statistics: Overview." Government of Canada. https://health-infobase.canada.ca/diabetes/.

Rafiq, Shamaila, and Per Bendix Jeppesen. 2018. "Body Mass Index, Vitamin D, and Type 2 Diabetes: A Systematic Review and Meta-Analysis." *Nutrients* 10 (9): 1182. https://doi.org/10.3390/nu10091182.

Robinson, Chris A., Gina Agarwal, and Kara Nerenberg. 2011. "Validating the CANRISK Prognostic Model for Assessing Diabetes Risk in Canada's Multi-Ethnic Population." *Chronic Diseases and Injuries in Canada* 32 (1): 19–31.

Statistics Canada. n.d.a. "Health of Canadians: Health Outcomes." Statistics Canada. https://www150.statcan.gc.ca/n1/pub/82-570-x/2024001/section2-eng.htm.

Statistics Canada. n.d.b. "Table 13-10-0394-01: Leading Causes of Death, Total Population, by Age Group." Statistics Canada. https://doi.org/10.25318/1310039401-eng.

Teboul, Alex. 2021. "Diabetes Health Indicators Dataset." Kaggle. https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset.

UC Irvine Machine Learning Repository. 2023. "ucimlrepo: Package to Import Datasets from the UC Irvine Machine Learning Repository." Python package version 0.0.7. https://github.com/uci-ml-repo/ucimlrepo.