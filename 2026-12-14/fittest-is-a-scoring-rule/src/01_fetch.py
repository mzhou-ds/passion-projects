"""Fetch CrossFit Games leaderboards (men=1, women=2), 2007-2026, from the
official public c3po API that powers games.crossfit.com. Saves tidy CSVs."""
import csv, time
from pathlib import Path
import requests

BASE = "https://c3po.crossfit.com/api/leaderboards/v2/competitions/games/{y}/leaderboards"
OUT = Path(__file__).resolve().parents[1] / "data"
OUT.mkdir(exist_ok=True)

def fetch(year, division):
    rows, page = [], 1
    while True:
        r = requests.get(BASE.format(y=year), params={"division": division, "page": page},
                         timeout=30, headers={"User-Agent": "Mozilla/5.0 (research)"})
        r.raise_for_status()
        j = r.json()
        rows += j["leaderboardRows"]
        if page >= j["pagination"]["totalPages"]:
            return rows
        page += 1
        time.sleep(0.3)

def main():
    athletes, scores = [], []
    for year in range(2007, 2027):
        for div, label in [(1, "Men"), (2, "Women")]:
            rows = fetch(year, div)
            print(year, label, len(rows))
            for row in rows:
                e = row["entrant"]
                athletes.append({
                    "year": year, "division": label,
                    "overall_rank": row["overallRank"], "overall_score": row["overallScore"],
                    "competitor_id": e["competitorId"], "name": e["competitorName"],
                    "country": e.get("countryOfOriginName", ""), "age": e.get("age", ""),
                    "height": e.get("height", ""), "weight": e.get("weight", ""),
                    "affiliate": e.get("affiliateName", ""), "n_scores": len(row["scores"]),
                })
                for s in row["scores"]:
                    scores.append({
                        "year": year, "division": label, "competitor_id": e["competitorId"],
                        "name": e["competitorName"], "ordinal": s["ordinal"],
                        "rank": s["rank"], "points": s["score"],
                        "score_display": s["scoreDisplay"], "valid": s["valid"],
                    })
            time.sleep(0.3)
    for fname, data in [("athletes.csv", athletes), ("event_scores.csv", scores)]:
        with open(OUT / fname, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader(); w.writerows(data)
    print("athletes", len(athletes), "scores", len(scores))

if __name__ == "__main__":
    main()
