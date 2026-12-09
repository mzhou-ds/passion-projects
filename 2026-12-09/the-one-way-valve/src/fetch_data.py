"""Rebuild ../data aggregates from the public sources.

Canada: Statistics Canada table 17-10-0147-01 (first names at birth by
sex at birth), full-table CSV zip. The uncompressed CSV is ~580 MB, so
it is streamed and only Frequency rows with a published value are kept
(names given to fewer than 5 babies are suppressed by StatCan).

United States: SSA national and state baby-name files. ssa.gov blocks
this machine, so the identical public-domain files are pulled from the
Hugging Face mirror nkrishnaswami/us-ssa-baby-names-{national,states},
whose ETL is at github.com/nkrishnaswami/babynames.

Names are normalised to an accent/hyphen-stripped uppercase key for
cross-border matching; the original spelling is kept for display.
"""
import io
import re
import unicodedata
import zipfile
from pathlib import Path

import pandas as pd
import requests

DATA = Path(__file__).resolve().parent.parent / "data"
DATA.mkdir(exist_ok=True)
UA = {"User-Agent": "musing-with-mike research (github.com/mzhou-ds/passion-projects)"}


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z]", "", s)


def fetch_canada():
    url = "https://www150.statcan.gc.ca/n1/tbl/csv/17100147-eng.zip"
    blob = requests.get(url, headers=UA, timeout=300).content
    rows = []
    with zipfile.ZipFile(io.BytesIO(blob)).open("17100147.csv") as f:
        for chunk in pd.read_csv(
                f, usecols=["REF_DATE", "Sex at birth", "First name at birth",
                            "Indicator", "VALUE"],
                chunksize=500_000, dtype=str):
            rows.append(chunk[(chunk.Indicator == "Frequency")
                              & chunk.VALUE.notna() & (chunk.VALUE != "")])
    ca = pd.concat(rows)
    ca.columns = ["year", "sex", "name", "indicator", "count"]
    ca["year"] = ca.year.astype(int)
    ca["count"] = pd.to_numeric(ca["count"], errors="coerce")
    ca = ca.dropna(subset=["count"])
    ca["count"] = ca["count"].astype(int)
    ca["sex"] = ca.sex.map({"Male": "M", "Female": "F"})
    ca["key"] = ca.name.map(norm)
    ca = (ca[ca.key != ""]
          .groupby(["year", "sex", "key"], as_index=False)
          .agg(count=("count", "sum"), name=("name", "first")))
    ca.to_csv(DATA / "ca_names.csv.gz", index=False)
    print("canada", ca.shape)


def fetch_us():
    base = "https://huggingface.co/datasets/nkrishnaswami/{}/resolve/main/{}"
    us = pd.read_csv(base.format("us-ssa-baby-names-national",
                                 "names_ranks_counts.csv"))
    us = us[us.year.between(1991, 2024)].copy()
    us["key"] = us.name.map(norm)
    us = (us[us.key != ""]
          .groupby(["year", "sex", "key"], as_index=False)
          .agg(count=("count", "sum"), name=("name", "first")))
    us.to_csv(DATA / "us_names.csv.gz", index=False)
    print("us national", us.shape)

    st = pd.read_csv(base.format("us-ssa-baby-names-states",
                                 "namesbystate_ranks_counts.csv"),
                     usecols=["state", "sex", "year", "name", "count"])
    st = st[st.year.isin([1995, 2005, 2015, 2024]) & ~st.state.isin(["PR", "TR"])].copy()
    st["key"] = st.name.map(norm)
    st = (st[st.key != ""]
          .groupby(["state", "year", "sex", "key"], as_index=False)["count"].sum())
    st.to_csv(DATA / "us_states_selected.csv.gz", index=False)
    print("us states", st.shape)


if __name__ == "__main__":
    fetch_canada()
    fetch_us()
