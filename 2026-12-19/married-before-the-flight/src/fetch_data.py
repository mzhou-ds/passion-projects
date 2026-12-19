"""Download ACS 2024 1-year PUMS person file + data dictionary.

Source: U.S. Census Bureau, American Community Survey 2024 1-year
Public Use Microdata Sample (person records, national file).
https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_pus.zip
Dictionary:
https://www2.census.gov/programs-surveys/acs/tech_docs/pums/data_dict/PUMS_Data_Dictionary_2024.csv
Files land in data/raw/ (gitignored; ~575 MB zip). If you already have the
zip from build #92 (2026-12-10/marry-inside-the-job/data/raw/), copy or
symlink it here instead of re-downloading.
"""
import pathlib
import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
FILES = {
    "csv_pus.zip": "https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_pus.zip",
    "PUMS_Data_Dictionary_2024.csv": "https://www2.census.gov/programs-surveys/acs/tech_docs/pums/data_dict/PUMS_Data_Dictionary_2024.csv",
}

if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        dest = RAW / name
        if dest.exists():
            print("have", name)
            continue
        print("downloading", url, flush=True)
        with requests.get(url, stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(dest, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
        print("saved", dest, dest.stat().st_size)
