# Loan default dashboard

Open `loan_dashboard.html` in a browser. The dashboard works offline and contains aggregated counts only.

Use the filters to select a cohort, grade, term, issue year or purpose. Reset filters restores the full resolved cohort. Charged-off share uses Fully Paid plus Charged Off as the denominator.

To rebuild, place the full Kaggle gzip in `data/full` using `python scripts/00_download_full.py`, then run `python scripts/06_build_dashboard.py` from the project root. The script verifies the source checksum and reads the data in chunks.
