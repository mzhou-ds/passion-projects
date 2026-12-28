"""Download raw inputs into data/raw/ (not committed; ~500MB total).

Sources (see SOURCES.md):
- Meta Social Connectedness Index via Humanitarian Data Exchange:
  us_counties.csv (245MB), country.csv, gadm1.csv (272MB, filtered to CA/US rows)
- Census 2024 Gazetteer county centroids
- Census county population estimates 2020-2024 (co-est2024-alldata)
- County Health Rankings 2025 analytic data (income, education, rural, age)
- Plotly county GeoJSON for maps
"""
import subprocess
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

HDX = "https://data.humdata.org/dataset/e9988552-74e4-4ff4-943f-c782ac8bca87/resource"
FILES = {
    "us_counties.csv": f"{HDX}/97dc352f-c9c5-47d6-a6ef-88709e14006c/download/us_counties.csv",
    "country.csv": f"{HDX}/652cf9c9-541f-47de-8d53-ff818062bd0c/download/country.csv",
    "gadm1.csv": f"{HDX}/8e1b8b59-c12e-48ea-9af3-41dde75916d5/download/gadm1.csv",
    "gaz.zip": "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_counties_national.zip",
    "co-est2024.csv": "https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/counties/totals/co-est2024-alldata.csv",
    "chr2025.csv": "https://www.countyhealthrankings.org/sites/default/files/media/document/analytic_data2025.csv",
    "counties.geojson": "https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json",
}

for name, url in FILES.items():
    dest = RAW / name
    if dest.exists() and dest.stat().st_size > 0:
        print("skip", name)
        continue
    print("downloading", name)
    subprocess.run(["curl", "-sL", "-o", str(dest), url], check=True)

subprocess.run(["unzip", "-o", "gaz.zip"], cwd=RAW, check=True)

# Keep only Canada/US GADM1 rows (provinces x states), then drop the 272MB file.
gadm = RAW / "gadm1.csv"
if gadm.exists():
    keep = []
    with open(gadm) as f:
        header = f.readline()
        for line in f:
            if line.startswith(("CA,US,", "CA,CA,", "US,CA,")):
                keep.append(line)
    (RAW / "gadm1_can_usa.csv").write_text(header + "".join(keep))
    gadm.unlink()
    print("gadm1 filtered to", len(keep), "CA/US rows")
print("done ->", RAW)
