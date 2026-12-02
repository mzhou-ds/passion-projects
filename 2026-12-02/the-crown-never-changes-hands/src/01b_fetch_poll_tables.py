"""Parse the remaining DJ Mag poll tables (festivals + clubs top 5 by year)
from the already-fetched DJ Mag Top 100 DJs Wikipedia page.
Outputs: data/raw/djmag_festivals_top5.csv, data/raw/djmag_clubs_top5.csv
"""
import os, re, requests
import pandas as pd
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data", "raw")
HDR = {"User-Agent": "MusingWithMike research (personal project, mzhou-ds/passion-projects)"}

def clean(s):
    s = re.sub(r"\[\s*\d+\s*\]", "", s)
    return re.sub(r"\s+", " ", s).strip()

soup = BeautifulSoup(requests.get("https://en.wikipedia.org/wiki/DJ_Mag_Top_100_DJs",
                                  headers=HDR, timeout=30).text, "html.parser")
tables = soup.find_all("table", class_="wikitable")

def parse(t):
    rows = []
    for tr in t.find_all("tr"):
        cells = [clean(c.get_text(" ", strip=True)) for c in tr.find_all(["th", "td"])]
        if not cells or not re.match(r"^\d{4}$", cells[0]) or len(cells) < 6:
            continue
        rows.append([int(cells[0])] + cells[1:6])
    return pd.DataFrame(rows, columns=["year", "rank1", "rank2", "rank3", "rank4", "rank5"])

# table 2 = clubs (title row "DJ Mag top Clubs"), table 4 = festivals (header Year|1st..5th, 9 rows)
clubs = parse(tables[2]).sort_values("year")
clubs.to_csv(os.path.join(DATA, "djmag_clubs_top5.csv"), index=False)
print("clubs:", clubs.year.min(), "-", clubs.year.max(), len(clubs), "rows")
fest = parse(tables[4]).sort_values("year")
fest.to_csv(os.path.join(DATA, "djmag_festivals_top5.csv"), index=False)
print("festivals:", fest.year.min(), "-", fest.year.max(), len(fest), "rows")
print(fest.to_string())
print(clubs.head(3).to_string(), "\n", clubs.tail(3).to_string())
