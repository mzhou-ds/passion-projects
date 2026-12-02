"""Fetch the full DJ Mag Top 100 DJs 2026 list (positions 1-100, with 2025
position / movement) from technoairlines.com, which republishes DJ Mag's
announcement of 6 Oct 2026. Cross-checked against djmag.com via search
results (Guetta #1, Garrix #2, Anyma #3, Alok #4, DVLM #5).
Output: data/raw/djmag_top100_2026.csv
"""
import os, re, requests
import pandas as pd
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data", "raw")
os.makedirs(DATA, exist_ok=True)
HDR = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}

r = requests.get("https://www.technoairlines.com/blog/dj-mag-top-100-djs-2026-results",
                 headers=HDR, timeout=30)
r.raise_for_status()
open(os.path.join(DATA, "top100_2026_source.html"), "w").write(r.text)
soup = BeautifulSoup(r.text, "html.parser")

rows = []
for table in soup.find_all("table"):
    for tr in table.find_all("tr"):
        cells = [re.sub(r"\s+", " ", c.get_text(" ", strip=True)) for c in tr.find_all(["th", "td"])]
        if len(cells) >= 3 and re.match(r"^\d{1,3}$", cells[0] or ""):
            rows.append(cells)
# dedupe by rank, keep first occurrence with an artist name
seen, out = set(), []
for c in rows:
    rank = int(c[0])
    if rank in seen or rank < 1 or rank > 100:
        continue
    artist = c[1]
    if not artist or artist.lower() in ("dj", "no."):
        continue
    seen.add(rank)
    out.append({"rank_2026": rank, "artist": artist,
                "rank_2025_raw": c[2] if len(c) > 2 else "",
                "change_raw": c[3] if len(c) > 3 else ""})
df = pd.DataFrame(out).sort_values("rank_2026")
print("rows parsed:", len(df))
print(df.head(12).to_string())
print(df.tail(8).to_string())
df.to_csv(os.path.join(DATA, "djmag_top100_2026.csv"), index=False)
