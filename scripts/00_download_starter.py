"""Retrieve the public starter sample and create the reduced discovery CSV."""
from pathlib import Path
import urllib.request,csv,io,hashlib
url="https://raw.githubusercontent.com/BrielleCS/LendingClub-Loan-Portfolio-Analysis/main/data/accepted_loans_sample.csv"
with urllib.request.urlopen(url,timeout=60) as response:
    data=response.read()
if hashlib.sha256(data).hexdigest()!='6316e220c233052b759d7658de8622e9086ca19cd455ba7940f5dd26cef2bee2':
    raise ValueError("Starter file changed. Review the source before continuing.")
folder=Path("data"); folder.mkdir(exist_ok=True)
(folder/"raw_lendingclub_sample.csv").write_bytes(data)
fields=["loan_amnt","term","int_rate","grade","annual_inc","issue_d","loan_status","purpose","fico_range_low","fico_range_high"]
with (folder/"loans.csv").open("w",encoding="utf-8",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore")
    writer.writeheader()
    writer.writerows(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
print("Starter files saved in data/")
