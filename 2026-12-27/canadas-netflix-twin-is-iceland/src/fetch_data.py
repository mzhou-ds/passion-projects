"""Download Netflix's official weekly Top 10 TSVs (country + global).

Source: Netflix Tudum Top 10 data files, published weekly.
  https://www.netflix.com/tudum/top10/data/all-weeks-countries.tsv
  https://www.netflix.com/tudum/top10/data/all-weeks-global.tsv
Raw files land in data/raw/ (gitignored, ~34 MB); every number in the
README is regenerated from them by src/analysis.py.
"""
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw"
FILES = {
    "countries.tsv": "https://www.netflix.com/tudum/top10/data/all-weeks-countries.tsv",
    "global.tsv": "https://www.netflix.com/tudum/top10/data/all-weeks-global.tsv",
}


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        out = RAW / name
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as r, open(out, "wb") as f:
            f.write(r.read())
        print(f"{name}: {out.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
