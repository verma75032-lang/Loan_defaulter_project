# Loan Defaulter Project

An exploratory LendingClub loan default analysis, with reproducible notebooks, full-dataset validation and an offline interactive dashboard.

## Findings

The full accepted-loan file contains 2,260,701 rows. Among 1,345,310 loans with an exact status of Fully Paid or Charged Off, 268,559 were charged off (20.0%). Charged-off shares were 16.0% for 36-month loans and 32.4% for 60-month loans. These descriptive comparisons are sensitive to loan maturity and borrower mix.

## Project contents

- `01_data_discovery.ipynb` through `04_business_insights.ipynb` cover the starter sample.
- `05_full_dataset_validation.ipynb` validates findings on the full accepted-loan file.
- `dashboard/loan_dashboard.html` opens offline and contains aggregated results.
- `reports/` contains tables, charts, findings and the presentation outline.
- `docs/` contains the column guide and editable project record.
- `scripts/` contains data download and analysis scripts.

## Reproduce

Install dependencies with `python -m pip install -r requirements.txt`.

For the starter notebooks, run `python scripts/00_download_starter.py`, then execute notebooks 01 through 04 in order with Jupyter. Notebook 02 creates the cleaned CSV used by 03 and 04.

For full validation, run `python scripts/00_download_full.py`, then execute notebook 05 or run `python scripts/05_validate_full.py`. The full download is approximately 393 MB. To rebuild the dashboard, run `python scripts/06_build_dashboard.py` from the project root.

## Data sources and scope

- [Starter sample](https://github.com/BrielleCS/LendingClub-Loan-Portfolio-Analysis/blob/main/data/accepted_loans_sample.csv)
- [Full accepted-loan dataset](https://www.kaggle.com/datasets/wordsforthewise/lending-club)

Raw loan files are excluded from this repository. Download scripts verify the checksums used for this analysis. The outcome uses exact Fully Paid and Charged Off statuses. Other statuses are excluded. Results describe resolved loans and do not establish causation.
