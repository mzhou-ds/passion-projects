#!/usr/bin/env python3
"""Fetch the Wikisource (proofread, public-domain) texts for this build.

Sources
-------
* Tao Te Ching, James Legge (1891), Sacred Books of the East vol. 39:
  Wikisource page "Tâo Teh King" (single page, 81 chapters).
* Confucian Analects, James Legge (1861), The Chinese Classics vol. 1:
  Wikisource pages "The Chinese Classics/Volume 1/Confucian Analects/I" .. "/XX".

Archive.org OCR texts (Carus, Chalmers, Medhurst, Soothill, Ku) are already
in data/raw/, downloaded 2026-12-04; see data/raw/manifest.json for ids.
Wikisource is fetched through its API with a descriptive User-Agent.
"""
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "data" / "raw"
API = "https://en.wikisource.org/w/api.php"
UA = {"User-Agent": "MuseBot-research/1.0 (daily-build; contact via github.com/mzhou-ds)"}

ROMAN20 = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X",
            "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX"]


def fetch_wikitext(title):
    params = urllib.parse.urlencode({
        "action": "parse", "page": title, "prop": "wikitext", "format": "json",
    })
    req = urllib.request.Request(f"{API}?{params}", headers=UA)
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    return data["parse"]["wikitext"]["*"]


def main():
    # Legge, Tao Te Ching (one page, 81 chapters)
    tao = fetch_wikitext("Tâo Teh King")
    (RAW / "tao_legge_wikisource.txt").write_text(tao, encoding="utf-8")
    print("tao legge:", len(tao), "chars")
    time.sleep(1)

    # Legge, Analects (20 book pages)
    books = {}
    for rn in ROMAN20:
        title = f"The Chinese Classics/Volume 1/Confucian Analects/{rn}"
        books[rn] = fetch_wikitext(title)
        print("analects legge book", rn, ":", len(books[rn]), "chars")
        time.sleep(0.5)
    (RAW / "analects_legge_wikisource.json").write_text(
        json.dumps(books, ensure_ascii=False, indent=1), encoding="utf-8")

    print("done")


if __name__ == "__main__":
    main()
