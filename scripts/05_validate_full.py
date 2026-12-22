"""Validate the starter findings against the full accepted-loan file.

Run from the project root with: python scripts/05_validate_full.py
The raw Kaggle gzip is kept outside the compact project ZIP.
"""
from pathlib import Path
from collections import Counter
import hashlib
import json
import pandas as pd

RAW = Path("data/full/accepted_2007_to_2018Q4.csv.gz")
OUT = Path("reports/full_validation")
EXPECTED_SHA256 = "55c16f75120f897683f02e7aabcf080d0e4a20c4832feb1d592cfa941bd62a2d"
URL = "https://www.kaggle.com/datasets/wordsforthewise/lending-club"
COLS = ["loan_amnt","term","int_rate","grade","annual_inc","issue_d",
        "loan_status","purpose","fico_range_low","fico_range_high"]

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    with RAW.open("rb") as f:
        for block in iter(lambda: f.read(1024*1024), b""):
            digest.update(block)
    if digest.hexdigest() != EXPECTED_SHA256:
        raise ValueError("Raw file checksum differs from the validated download.")
    statuses = Counter()
    total = bad_dates = bad_terms = 0
    pieces = {}
    numeric = []
    cohorts = ["all_resolved", "seasoned_2013"]
    groups = {"grade":["grade"], "term":["term_months"], "purpose":["purpose"],
              "grade_term":["grade","term_months"], "year":["issue_year"]}
    for chunk in pd.read_csv(RAW, usecols=COLS, chunksize=100_000, low_memory=False):
        total += len(chunk)
        for col in ["term","grade","issue_d","loan_status","purpose"]:
            chunk[col] = chunk[col].astype("string").str.strip()
        statuses.update(chunk.loan_status.fillna("<missing>").tolist())
        dates = pd.to_datetime(chunk.issue_d, format="%b-%Y", errors="coerce")
        terms = chunk.term.str.extract(r"^(\d+) months$", expand=False)
        chunk["term_months"] = pd.to_numeric(terms, errors="coerce").astype("Int64")
        chunk["issue_year"] = dates.dt.year
        bad_dates += int(dates.isna().sum())
        bad_terms += int(chunk.term_months.isna().sum())
        resolved = chunk[chunk.loan_status.isin(["Fully Paid","Charged Off"])].copy()
        resolved["default"] = resolved.loan_status.eq("Charged Off").astype("int64")
        resolved["seasoned"] = dates.loc[resolved.index].le(pd.Timestamp("2013-12-01"))
        numeric.append(resolved[["default","loan_amnt","int_rate","annual_inc",
                                 "fico_range_low","fico_range_high"]].copy())
        for cohort in cohorts:
            frame = resolved if cohort == "all_resolved" else resolved[resolved.seasoned]
            for name, keys in groups.items():
                part = frame.groupby(keys, observed=True, dropna=False)["default"].agg(
                    loans="size", charged_off="sum")
                pieces.setdefault((cohort,name), []).append(part)
    nums = pd.concat(numeric, ignore_index=True)
    tables = {}
    for (cohort,name), parts in pieces.items():
        table = pd.concat(parts).groupby(level=list(range(len(groups[name]))), dropna=False).sum()
        table["rate"] = table.charged_off / table.loans
        tables[(cohort,name)] = table
        table.to_csv(OUT/f"{cohort}_{name}.csv")
    pd.DataFrame(statuses.items(),columns=["loan_status","loans"]).sort_values(
        "loans",ascending=False).to_csv(OUT/"all_statuses.csv",index=False)
    numeric_summary = nums.groupby("default").agg(["count","median","min","max"])
    numeric_summary.to_csv(OUT/"resolved_numeric_summary.csv")
    summaries = {}
    for cohort in cohorts:
        g = tables[(cohort,"grade_term")].reset_index()
        n = g.pivot(index="grade",columns="term_months",values="loans")
        r = g.pivot(index="grade",columns="term_months",values="rate")
        eligible = pd.Index([g for g in ["B","C","D","E"]
                              if g in n.index and (n.loc[g,[36,60]] >= 20).all()])
        weights = n.loc[eligible,[36,60]].sum(axis=1).astype(float)
        weights /= weights.sum()
        standardized = r.loc[eligible,[36,60]].mul(weights,axis=0).sum()
        summaries[cohort] = {"grades":list(eligible), "standardized_36":float(standardized.loc[36]),
                             "standardized_60":float(standardized.loc[60])}
        pd.DataFrame({"weight":weights}).to_csv(OUT/f"{cohort}_grade_weights.csv")
    nresolved = int(nums["default"].count())
    charged = int(nums["default"].sum())
    metadata = {"source":URL,"sha256":digest.hexdigest(),"all_rows":total,
                "resolved_rows":nresolved,"charged_off":charged,"fully_paid":nresolved-charged,
                "unparsed_issue_dates":bad_dates,"unparsed_terms":bad_terms,
                "standardization":summaries}
    (OUT/"validation_metadata.json").write_text(json.dumps(metadata,indent=2),encoding="utf-8")
    lines = ["# Full LendingClub validation", "",
        f"Source: [Kaggle accepted loans]({URL}). SHA-256: `{digest.hexdigest()}`.", "",
        f"The file contains {total:,} rows. {nresolved:,} have an exact status of Fully Paid or Charged Off. "
        f"Among these, {charged:,} were charged off ({charged/nresolved:.1%}).",
        f"{bad_dates:,} rows have an unparsed issue date and {bad_terms:,} have an unparsed term. "
        "Other statuses, including Default and policy-exception labels, are excluded to match the starter definition. "
        "The status inventory is in all_statuses.csv.", "",
        "## Comparison with the starter sample", "",
        "| Metric | Starter sample | Full resolved | Seasoned resolved |",
        "|---|---:|---:|---:|"]
    for label, group, key in [("Grade A","grade","A"),("Grade E","grade","E"),
                              ("36 months","term",36),("60 months","term",60),
                              ("Debt consolidation","purpose","debt_consolidation")]:
        vals=[]
        for cohort in cohorts:
            row=tables[(cohort,group)].loc[key]
            vals.append(f"{row.rate:.1%} (n={int(row.loans):,})")
        starter={"Grade A":"4.8%","Grade E":"39.5%","36 months":"14.6%",
                 "60 months":"34.4%","Debt consolidation":"22.5%"}[label]
        lines.append(f"| {label} | {starter} | {vals[0]} | {vals[1]} |")
    lines += ["", "Seasoned resolved loans were issued by December 2013. "
              "This conservative cutoff gives both 36- and 60-month terms time to reach their scheduled end by December 2018. "
              "It is a sensitivity check, and unresolved loans remain excluded.", "",
              "## Grade-standardized term comparison", ""]
    for cohort in cohorts:
        s=summaries[cohort]
        lines.append(f"* {cohort}: grades {', '.join(s['grades'])}, "
                     f"{s['standardized_36']:.1%} for 36 months and {s['standardized_60']:.1%} for 60 months "
                     f"({(s['standardized_60']-s['standardized_36'])*100:.1f} percentage points).")
    lines += ["", "Grades B through E match the starter comparison and must have at least 20 loans in each term. "
              "Rates are weighted by the pooled grade distribution in each cohort. "
              "This accounts for grade mix alone.", "", "## Numeric comparisons", ""]
    for col,unit in [("loan_amnt","USD"),("int_rate","%"),("annual_inc","USD"),("fico_range_low","points")]:
        x,y = numeric_summary.loc[0,(col,"median")], numeric_summary.loc[1,(col,"median")]
        lines.append(f"* Median {col}: {x:,.2f} {unit} Fully Paid, {y:,.2f} {unit} Charged Off.")
    lines += ["", "The starter sample's median income was USD 65,000 for Fully Paid and USD 67,000 for Charged Off. "
              "The full resolved data reverses that ordering. The loan amount and interest rate differences retain their direction."]
    lines += ["", "## Interpretation", "",
              "The full resolved file supports the starter's higher charged-off share for grade E than grade A "
              "and for 60-month loans than 36-month loans. The grade-standardized gap is smaller than the raw gap. "
              "Debt consolidation remains a large group. "
              "The resolved-only measure is subject to selection and loan maturity. "
              "The seasoned comparison uses earlier vintages, which may differ from later lending. "
              "Grade standardization does not account for other borrower characteristics or origination year. "
              "These descriptive results do not establish causation or justify underwriting changes on their own.", ""]
    (OUT/"full_validation_report.md").write_text("\n".join(lines),encoding="utf-8")
    print(json.dumps(metadata,indent=2))
    print("Saved",OUT)

if __name__ == "__main__":
    main()
