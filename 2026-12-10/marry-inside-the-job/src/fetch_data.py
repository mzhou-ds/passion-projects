"""Download ACS 2024 1-year PUMS person file + data dictionary.

Source: U.S. Census Bureau, American Community Survey 2024 1-year
Public Use Microdata Sample (person records, national file).
https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_pus.zip
Dictionary:
https://www2.census.gov/programs-surveys/acs/tech_docs/pums/data_dict/PUMS_Data_Dictionary_2024.csv
Files land in data/raw/ (gitignored; ~575 MB zip).
"""
import pathlib
import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
FILES = {
    "csv_pus.zip": "https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_pus.zip",
    "csv_pca.zip": "https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_pca.zip",
    "PUMS_Data_Dictionary_2024.csv": "https://www2.census.gov/programs-surveys/acs/tech_docs/pums/data_dict/PUMS_Data_Dictionary_2024.csv",
}


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        dest = RAW / name
        if dest.exists() and dest.stat().st_size > 1000:
            print(f"skip {name} ({dest.stat().st_size/1e6:.0f} MB already present)")
            continue
        print(f"downloading {url}")
        with requests.get(url, stream=True, timeout=600) as r:
            r.raise_for_status()
            with open(dest, "wb") as f:
                for chunk in r.iter_content(chunk_size=1 << 20):
                    f.write(chunk)
        print(f"  -> {dest} ({dest.stat().st_size/1e6:.0f} MB)")


if __name__ == "__main__":
    main()
