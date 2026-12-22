"""Download the public Kaggle accepted-loan gzip from the project root."""
from pathlib import Path
import hashlib
import urllib.request

URL="https://www.kaggle.com/api/v1/datasets/download/wordsforthewise/lending-club/accepted_2007_to_2018Q4.csv.gz"
SHA256="55c16f75120f897683f02e7aabcf080d0e4a20c4832feb1d592cfa941bd62a2d"
dest=Path("data/full/accepted_2007_to_2018Q4.csv.gz")
dest.parent.mkdir(parents=True,exist_ok=True)
if dest.exists():
    print("File already exists. Run the validation script to verify its checksum.")
else:
    part=dest.with_suffix(".gz.part")
    digest=hashlib.sha256()
    with urllib.request.urlopen(URL,timeout=120) as response, part.open("wb") as f:
        for block in iter(lambda: response.read(1024*1024),b""):
            digest.update(block)
            f.write(block)
    if digest.hexdigest()!=SHA256:
        raise ValueError("Checksum mismatch. Inspect the partial download before using it.")
    part.replace(dest)
    print("Downloaded and verified",dest)
