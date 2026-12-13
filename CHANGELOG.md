# Changelog

All notable changes to this project are listed in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## Fixes from earlier feedback (Milestone 4)

Each entry gives the feedback, who gave it, what we changed, and a link to the evidence.

### Peer review

-   **Peer review (reviewer: [@nathanzhang96](https://github.com/nathanzhang96)):** the Methods section said the script stops if any validation check fails, but the duplicate check only raises a warning and keeps the duplicate rows.
    Added to the Methods section that duplicate rows only trigger a warning and are kept, because the survey has no respondent IDs, so identical answers can come from different people. ([#177](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/177))
-   **Peer review (reviewer: [@nathanzhang96](https://github.com/nathanzhang96)):** the Discussion did not consider how changing the 0.5 classification threshold would affect the trade-off between precision and recall.
    Added a paragraph to the section on improving the model explaining that raising the classification threshold above 0.5 could increase precision at the cost of recall, and so possibly increase the F1 score, while noting that false negatives are costly, so the threshold should balance false positives and false negatives. ([#196](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/196))
-   **Peer review (reviewer: [@nathanzhang96](https://github.com/nathanzhang96)):** `data/raw/` and `data/processed/` were not in `.gitignore`, although the analysis scripts generate them.
    Added `data/`, `results/` and the rendered reports in `reports/` to `.gitignore` and removed them from the repository, because `make all` rebuilds them. ([#183](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/183))
-   **Peer review (reviewer: [@cable12138](https://github.com/cable12138)):** raw Python code, such as the imports and the calls that display `bmi_summary`, `test_scores` and `confusion_matrix`, was visible in the rendered report.
    Set `echo: false` for the report, so only the tables, figures and text appear. ([#174](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/174))

### TA feedback on the repository files

-   **TA, Milestone 1:** the README's License section named only the data set's license, not the project's.
    Rewrote the section to name the project's licenses (the report under CC BY-NC-ND 4.0 and the code under MIT) and the data's source, linked to `LICENSE.md`, and added how to cite the project. ([#159](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/159))
-   **TA, Milestone 1:** the link to the report on GitHub Pages returned a 404 error.
    Fixed the broken GitHub Pages URL in the README. ([#107](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/107), [#108](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/108))
-   **TA, Milestone 1:** the Code of Conduct had spelling mistakes ("responsability", "reachout") and an invalid contact email.
    Corrected the spelling ("responsibilities", "reach out") and replaced the email with a valid one. ([#111](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/111))
-   **TA, Milestone 1:** the Code of Conduct did not clearly cite its source.
    Added an Attribution section that links to the Code of Conduct it was adapted from. ([#50](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/50))

### TA feedback on data validation

-   **TA, Milestone 3 (Data validation):** the CSV extension check could never fail, because the script built the path itself with a fixed file name, and the empty-row check was never what stopped the script, because a blank row first makes the BMI column checks fail. A check also only printed a warning when it failed.
    Changed `scripts/02_clean_validate_split.py` to take the path to the raw CSV file itself (`--raw-data data/raw/cdc_diabetes_health_indicators.csv`), so `read_raw_csv` now checks the file the user gives. Moved the empty-dataset and empty-row checks into their own schema, validated before the column checks, so a blank row stops the script with its own message. Validated the remaining checks with `lazy=True`, so every failed check is reported at once, made every failed check stop the script with an error that names it, and made the feature–feature correlation check stop the script instead of only warning. The duplicate check still only warns, because the survey has no respondent IDs. ([#NUMBER](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/NUMBER))

### TA feedback on the report

-   **TA, Milestone 1 (Summary):** the findings were not reported with numbers, their importance and limitations were not discussed, and accuracy was mentioned repeatedly.
    Rewrote the Summary to report the main results with numbers computed in the report (recall, precision, F1 score and ROC AUC), added what the results mean and their main limitations, and removed the sentences about F1 score versus accuracy. ([#166](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/166))
-   **TA, Milestone 1 (Introduction):** the data set was not described at a high level in the Introduction.
    Added a paragraph at the end of the Introduction describing the CDC Diabetes Health Indicators data set: the 2015 BRFSS survey of U.S. adults, its number of responses, and where it comes from, with citations. ([#172](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/172))
-   **TA, Milestone 1 (Introduction):** the target was not clearly defined, and it was unclear whether diabetes and prediabetes were separate groups.
    Moved the Data section into the Introduction, so the data set and the target are described before the Methods, and stated that diabetes status is binary: respondents with prediabetes or diabetes are grouped as 1 and respondents without diabetes are 0, so the model does not distinguish the two conditions. ([#172](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/172), [#189](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/189))
-   **TA, Milestone 1 (Methods):** the methods were not described clearly or thoroughly enough, the class imbalance was not quantified, and the choice of model was not justified.
    Justified logistic regression: it is interpretable, gives the probability of the positive class, and is a simple, standard baseline for one predictor ([#184](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/184)). Quantified the class imbalance with the percentage of respondents in each class, computed in the report. ([#193](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/193))
-   **TA, Milestone 1 (Discussion):** the Discussion should relate self-reported BMI to the results, address grouping prediabetes with diabetes, and distinguish association from cause and effect.
    Added that self-reported BMI tends to be under-reported, which adds noise and may weaken how well BMI separates the groups; that grouping prediabetes with diabetes may blur the relationship, so separating them is future work; and that the model shows BMI is associated with diabetes status, not that BMI causes diabetes. ([#198](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/198))
-   **TA, Milestone 1 (Discussion):** the argument about false positives was misleading, because the cited reference is about the cost of having diabetes, not of being misclassified.
    Rewrote the false-positive paragraph: a false positive from screening mainly leads to unnecessary confirmatory blood tests and worry, since diagnosis requires those tests, and removed the claim based on Parker et al. (2024). ([#198](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/198))

## [3.0.0] - 2026-12-14

### Added

-   A `Makefile`: `make all` runs the whole analysis and builds the project website in `docs/`, and `make clean` deletes everything it made. ([#181](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/181), [#206](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/206))
-   A project website on GitHub Pages, with a homepage built from the README, the report in HTML and PDF, and an about page. ([#206](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/206))
-   Functions in `src/`, each tested with pytest in `tests/`: `get_scores` ([#164](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/164)), `make_bmi_summary` ([#162](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/162)), `read_raw_csv` ([#181](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/181)) and `split_data` ([#195](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/195), [#194](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/194)).
-   pytest as a project dependency. ([#150](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/150))
-   Citations from a BibTeX file, with a reference list at the end of the report. ([#177](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/177))

### Changed

-   Changed `.gitignore` to ignore only the top-level `data/` and `results/` folders, so the website in `docs/` keeps its figure. ([#206](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/206))
-   Moved the report source to `reports/`, and added a table of contents and a PDF version of the report. ([#181](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/181))
-   Updated the README with how to run the analysis with `make all`, start again with `make clean`, and run the tests. ([#157](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/157))
-   Updated `CONTRIBUTING.md` for the new workflow. ([#160](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/160))