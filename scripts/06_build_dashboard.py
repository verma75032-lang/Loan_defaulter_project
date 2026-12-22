"""Build an offline dashboard from the full accepted-loan file."""
from pathlib import Path
import hashlib
import json
import pandas as pd

raw=Path("data/full/accepted_2007_to_2018Q4.csv.gz")
expected="55c16f75120f897683f02e7aabcf080d0e4a20c4832feb1d592cfa941bd62a2d"
digest=hashlib.sha256()
with raw.open("rb") as f:
    for block in iter(lambda:f.read(1024*1024),b""):
        digest.update(block)
if digest.hexdigest()!=expected:
    raise ValueError("Unexpected raw file checksum.")

parts=[]
cols=["grade","term","issue_d","purpose","loan_status","loan_amnt","int_rate"]
keys=["grade","term","year","purpose"]
for c in pd.read_csv(raw,usecols=cols,chunksize=100_000,low_memory=False):
    c=c[c.loan_status.isin(["Fully Paid","Charged Off"])].copy()
    c["year"]=pd.to_datetime(c.issue_d,format="%b-%Y",errors="coerce").dt.year
    c["term"]=c.term.str.extract(r"(\d+)",expand=False)
    c["grade"]=c.grade.fillna("Unknown")
    c["purpose"]=c.purpose.fillna("Unknown")
    c["term"]=c.term.fillna("Unknown")
    c["year"]=c.year.fillna(0).astype(int)
    c["charged"]=c.loan_status.eq("Charged Off").astype(int)
    c["loan_amnt"]=pd.to_numeric(c.loan_amnt,errors="coerce")
    c["int_rate"]=pd.to_numeric(c.int_rate,errors="coerce")
    parts.append(c.groupby(keys,dropna=False).agg(
        loans=("charged","size"),charged=("charged","sum"),
        amount_sum=("loan_amnt","sum"),amount_n=("loan_amnt","count"),
        rate_sum=("int_rate","sum"),rate_n=("int_rate","count")))
cube=pd.concat(parts).groupby(level=list(range(len(keys))),dropna=False).sum().reset_index()
records=cube.to_dict(orient="records")
out=Path("dashboard")
out.mkdir(exist_ok=True)
payload=json.dumps(records,separators=(",",":"),allow_nan=False)
(out/"dashboard_data.json").write_text(payload,encoding="utf-8")
template=Path("dashboard/dashboard_template.html").read_text(encoding="utf-8")
(out/"loan_dashboard.html").write_text(template.replace("/*DATA_JSON*/",payload),encoding="utf-8")
print("Dashboard groups:",len(records),"resolved loans:",int(cube.loans.sum()))
