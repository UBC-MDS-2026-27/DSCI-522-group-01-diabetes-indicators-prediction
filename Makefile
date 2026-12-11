# Makefile for the Diabetes Indicator Prediction analysis.
#
# Run it inside the container, from the root of this repository:
#     docker compose run --rm analysis-env make all
# Each rule names the files it makes (the targets), the files it needs
# (the input data, the script and the functions in src/ that the script uses),
# and the command that makes them. Make checks whether the target is missing
# or older than one of the files it needs.
# Python and Quarto commands start with `uv run`, because the container's
# Dockerfile doesn't put the uv environment (/opt/venv) first on the PATH.

# These targets are names for groups of steps, not files.
.PHONY : all clean publish

# Delete a target if its command fails after changing it.
.DELETE_ON_ERROR:

# Run the whole analysis, render the report and publish the website to docs/.
# It is the first target, so plain `make` runs it too.
all : publish

# 1. Download the raw data from the UCI Machine Learning Repository
# and save it as a CSV in data/raw/.
data/raw/cdc_diabetes_health_indicators.csv : scripts/01_download_data.py
	uv run python scripts/01_download_data.py \
		--dataset-id 891 \
		--data-to data/raw

# 2. Validate the raw data, and split it into a training set and a test set.
# One command makes both files, so both are targets.
# TODO: Add src/__init__.py and src/split_data.py when script 02 imports it
data/processed/train.csv data/processed/test.csv : data/raw/cdc_diabetes_health_indicators.csv \
    scripts/02_clean_validate_split.py src/read_raw_csv.py
	uv run python scripts/02_clean_validate_split.py \
		--raw-data data/raw \
		--data-to data/processed \
		--seed 522

# 3. Exploratory data analysis: plot the distribution of BMI by diabetes status
# and save a table of summary statistics for each group.
# TODO: Add src/__init__.py to the prerequisites
results/figures/bmi_distribution.png results/tables/bmi_summary.csv : data/processed/train.csv \
    scripts/03_eda.py src/make_bmi_summary.py
	uv run python scripts/03_eda.py \
		--train-data data/processed/train.csv \
		--plot-to results/figures/bmi_distribution.png \
		--table-to results/tables/bmi_summary.csv

# 4. Compare the classifiers by cross-validation and fit them on the training data.
# Save both fitted models and a table of the cross-validation results.
results/models/logistic_model.pkl results/models/dummy_model.pkl results/tables/cv_results.csv : data/processed/train.csv \
    scripts/04_model_pipeline.py
	uv run python scripts/04_model_pipeline.py \
		--training-data data/processed/train.csv \
		--model-to results/models \
		--table-to results/tables/cv_results.csv \
		--seed 522

# 5. Evaluate the fitted models on the test data.
# Save a table of test scores and the confusion matrix.
# TODO: Add src/__init__.py to the prerequisites
results/tables/test_scores.csv results/tables/confusion_matrix.csv : data/processed/test.csv \
    results/models/logistic_model.pkl results/models/dummy_model.pkl \
    scripts/05_model_evaluation.py src/get_scores.py
	uv run python scripts/05_model_evaluation.py \
		--test-data data/processed/test.csv \
		--logistic-model-from results/models/logistic_model.pkl \
		--dummy-model-from results/models/dummy_model.pkl \
		--results-to results/tables

# 6. Render the report to self-contained HTML and PDF.
reports/diabetes-indicators-prediction.html reports/diabetes-indicators-prediction.pdf : \
    reports/diabetes-indicators-prediction.qmd \
    reports/references.bib \
    _quarto.yml \
    results/figures/bmi_distribution.png \
    results/tables/bmi_summary.csv \
    results/tables/cv_results.csv \
    results/tables/test_scores.csv \
    results/tables/confusion_matrix.csv
	uv run quarto render reports/diabetes-indicators-prediction.qmd

# 7. Publish the HTML report and PDF to GitHub Pages.
publish : docs/index.html docs/diabetes-indicators-prediction.pdf

docs/index.html : reports/diabetes-indicators-prediction.html
	mkdir -p docs
	cp reports/diabetes-indicators-prediction.html docs/index.html
	touch docs/.nojekyll

docs/diabetes-indicators-prediction.pdf : reports/diabetes-indicators-prediction.pdf
	mkdir -p docs
	cp reports/diabetes-indicators-prediction.pdf docs/diabetes-indicators-prediction.pdf

# Remove generated analysis files and intermediate reports. Keep docs/.
clean :
	uv run rm -rf data results reports/diabetes-indicators-prediction_files
	uv run rm -f reports/diabetes-indicators-prediction.html \
		reports/diabetes-indicators-prediction.pdf