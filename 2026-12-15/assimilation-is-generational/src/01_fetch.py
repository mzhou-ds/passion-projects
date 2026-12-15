"""Fetch NHANES 2011-2018 (cycles G-J) public files from CDC/NCHS.

Files per cycle: demographics (DEMO), day-1 and day-2 total nutrients
(DR1TOT, DR2TOT), body measures (BMX), day-1 individual foods (DR1IFF).
2011 is the first cycle with a non-Hispanic Asian category (RIDRETH3=6),
which is why the window starts there. Raw XPT files land in data/raw/
(gitignored, ~450 MB); everything downstream reruns from the slim
person-level CSV committed under data/.
"""
import os
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "data", "raw")
os.makedirs(RAW, exist_ok=True)

CYCLES = {2011: "G", 2013: "H", 2015: "I", 2017: "J"}
FILES = ["DEMO", "DR1TOT", "DR2TOT", "BMX", "DR1IFF"]


def main():
    for year, sfx in CYCLES.items():
        for base in FILES:
            name = f"{base}_{sfx}.xpt"
            path = os.path.join(RAW, name)
            if os.path.exists(path) and os.path.getsize(path) > 100_000:
                print("have", name)
                continue
            url = (f"https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{year}"
                   f"/DataFiles/{name}")
            r = requests.get(url, timeout=180)
            r.raise_for_status()
            with open(path, "wb") as f:
                f.write(r.content)
            print("fetched", name, len(r.content))


if __name__ == "__main__":
    main()
