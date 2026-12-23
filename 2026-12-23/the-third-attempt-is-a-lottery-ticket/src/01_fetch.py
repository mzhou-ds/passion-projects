"""Download the OpenPowerlifting bulk CSV (public domain / CC0-style release).

Source: https://openpowerlifting.gitlab.io/opl-csv/  (nightly build)
The zip is ~165 MB, the CSV ~800 MB, so it lands in data/raw/ (gitignored)
rather than in the repo. Set OPL_CSV to point 02_analysis.py at an
existing copy instead.
"""
import pathlib, urllib.request, zipfile

URL = "https://openpowerlifting.gitlab.io/opl-csv/files/openpowerlifting-latest.zip"
RAW = pathlib.Path(__file__).resolve().parent.parent / "data" / "raw"

if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    zpath = RAW / "openpowerlifting-latest.zip"
    print("downloading", URL)
    urllib.request.urlretrieve(URL, zpath)
    with zipfile.ZipFile(zpath) as z:
        z.extractall(RAW)
    for p in sorted(RAW.rglob("*.csv")):
        print(p, p.stat().st_size)
