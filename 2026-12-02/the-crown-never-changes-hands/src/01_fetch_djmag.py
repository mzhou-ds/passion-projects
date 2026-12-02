"""Fetch DJ Mag Top 100 DJs history from Wikipedia.

Sources (accessed 2026-12-02):
- https://en.wikipedia.org/wiki/DJ_Mag_Top_100_DJs
    * Top 5 DJs by year (public vote era, 1997-2025)
    * Top 3 DJs by year (magazine-voted era, 1991-1996)
    * Top 5 Festivals by year (2019-2026) - bonus dataset
- https://en.wikipedia.org/wiki/DJ_Mag (cross-check)
Outputs (data/raw/): djmag_top5_1997_2025.csv, djmag_top3_1991_1996.csv,
    djmag_festivals_top5_2019_2026.csv
"""
import os, re, requests
import pandas as pd
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data", "raw")
os.makedirs(DATA, exist_ok=True)
HDR = {"User-Agent": "MusingWithMike research (personal project, mzhou-ds/passion-projects)"}

def clean(s):
    s = re.sub(r"\[\s*\d+\s*\]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def get_soup(url):
    r = requests.get(url, headers=HDR, timeout=30)
    r.raise_for_status()
    return BeautifulSoup(r.text, "html.parser")

def parse_year_table(t, n_ranks):
    """Parse a table whose data rows start with a 4-digit year; first row may be a title."""
    rows = []
    for tr in t.find_all("tr"):
        cells = [clean(c.get_text(" ", strip=True)) for c in tr.find_all(["th", "td"])]
        if not cells or not re.match(r"^\d{4}", cells[0]):
            continue
        if len(cells) < n_ranks + 1:
            continue
        rows.append([int(cells[0][:4])] + cells[1:n_ranks + 1])
    return rows

soup = get_soup("https://en.wikipedia.org/wiki/DJ_Mag_Top_100_DJs")
tables = soup.find_all("table", class_="wikitable")
for i, t in enumerate(tables):
    title = " | ".join(clean(c.get_text(" ", strip=True)) for c in t.find_all("tr")[0].find_all(["th", "td"]))
    print(f"table {i}: {title[:100]}  rows={len(t.find_all('tr'))}")

def save(rows, cols, fname):
    df = pd.DataFrame(rows, columns=cols).sort_values("year").drop_duplicates("year")
    df.to_csv(os.path.join(DATA, fname), index=False)
    print(fname, "years:", df.year.min(), "-", df.year.max(), "rows:", len(df))
    return df

# Identify tables by their title row text
for t in tables:
    title = " ".join(clean(c.get_text(" ", strip=True)) for c in t.find_all("tr")[0].find_all(["th", "td"]))
    if "Top 5 DJs" in title and "publicly" in title:
        df5 = save(parse_year_table(t, 5), ["year", "rank1", "rank2", "rank3", "rank4", "rank5"],
                   "djmag_top5_1997_2025.csv")
        print(df5.to_string())
    elif "Top 3 DJs" in title:
        df3 = save(parse_year_table(t, 3), ["year", "rank1", "rank2", "rank3"],
                   "djmag_top3_1991_1996.csv")
        print(df3.to_string())
    elif "Festival" in title or "festival" in title.lower():
        rows = parse_year_table(t, 5)
        if rows:
            dff = save(rows, ["year", "rank1", "rank2", "rank3", "rank4", "rank5"],
                       "djmag_festivals_top5_2019_2026.csv")
            print(dff.to_string())
