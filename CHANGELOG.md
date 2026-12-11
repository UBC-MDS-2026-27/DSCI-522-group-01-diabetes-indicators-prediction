# Changelog

All notable changes to this project are listed in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## Fixes from earlier feedback (Milestone 4)

Each entry gives the feedback, who gave it, what we changed, and a link to the evidence.

### Peer review

-   **Peer review (reviewer: [@cable12138](https://github.com/cable12138)):** raw Python code, such as the imports and the calls that display `bmi_summary`, `test_scores` and `confusion_matrix`, was visible in the rendered report.
    Set `echo: false` in the report's YAML header, so only the tables, figures and text appear. ([#174](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/174))
-   **Peer review (reviewer: [@nathanzhang96](https://github.com/nathanzhang96)):** the Methods section said the script stops if any validation check fails, but the duplicate check only raises a warning and keeps the duplicate rows.
    Added a sentence to the Methods section explaining that duplicate rows only trigger a warning and are kept, because the survey has no respondent IDs, so identical answers can come from different people. ([#177](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/177))
-   **Peer review (reviewer: [@nathanzhang96](https://github.com/nathanzhang96)):** `data/raw/` and `data/processed/` were not in `.gitignore`, although the analysis scripts generate them.
    Added `data/`, `results/` and the rendered reports in `reports/` to `.gitignore`, and removed them from the repository, because `make all` rebuilds them. ([#183](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/183))
-   **Peer review (reviewer: [@nathanzhang96](https://github.com/nathanzhang96)):** the Discussion did not consider how changing the 0.5 classification threshold would affect the trade-off between precision and recall.
    Added a few sentences to the Discussion on how a different threshold would trade precision against recall in diabetes screening, as a direction for future work. ([#PR](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/PR))
-   **Peer review (reviewer: @[their-username]):** the report did not explain why logistic regression was chosen.
    Added a justification to the Methods section: logistic regression is interpretable, gives the probability of the positive class, and is a simple, standard baseline for binary classification with one predictor. ([#184](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/184))

### TA feedback

-   **TA, Milestone [1 or 2]:** [paste the TA's comment].
    Rewrote the data description in the report to explain where the data come from, what each row is, and that prediabetes and diabetes are grouped into one target class. ([#172](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/172))
-   **TA, Milestone [1 or 2]:** [paste the TA's comment].
    [What you changed.] ([#PR](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/PR))

## [3.0.0] - 2026-12-14

### Added

-   A `Makefile`: `make all` runs the whole analysis, renders the report and publishes it to `docs/`, and `make clean` deletes everything the pipeline made except `docs/`. ([#181](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/181))
-   Functions in `src/`, each tested with pytest in `tests/`: `get_scores` ([#164](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/164)), `make_bmi_summary` ([#162](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/162), [#167](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/167)) and `read_raw_csv` ([#181](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/181)).
-   pytest as a project dependency. ([#150](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/150))
-   Citations from a BibTeX file, with a reference list at the end of the report. ([#177](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/177))

### Changed

-   Moved the report source to `reports/`, and added a table of contents and a PDF version of the report. ([#181](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/181))
-   Updated the README with how to run the analysis with `make all`, start again with `make clean`, and run the tests. ([#157](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/157))
-   Updated `CONTRIBUTING.md` for the new workflow. ([#160](https://github.com/UBC-MDS-2026-27/DSCI-522-group-01-diabetes-indicators-prediction/pull/160))