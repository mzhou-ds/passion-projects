"""Build the philosopher funnel table and print headline numbers.

Stages per philosopher:
  attention   human English-Wikipedia pageviews/month, Dec 2024-Nov 2025
              (agent=user; the all-agents series is bot-inflated for Laozi)
  curiosity   flagship-work article pageviews/month, same window
  commitment  Project Gutenberg downloads in the last 30 days, summed over
              every English text edition in the official catalog
              (Gutendex download_count; "Index of..." volumes excluded)

Buddha series is spliced across the Nov 2022 article rename
(Gautama_Buddha -> The_Buddha). Trends are share of total en.wikipedia
human pageviews, so Wikipedia-wide drift is normalized out.
"""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

spec = importlib.util.spec_from_file_location(
    "fetch", Path(__file__).parent / "01_fetch.py")
fetch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetch)
ROSTER = fetch.ROSTER

DATA = Path(__file__).resolve().parent.parent / "data"
pv = json.loads((DATA / "raw_pageviews.json").read_text())
total_pv = json.loads((DATA / "raw_pageviews_total.json").read_text())
downloads = json.loads((DATA / "raw_downloads.json").read_text())

# splice Buddha across rename
spliced = dict(pv["The_Buddha"])
for k, v in pv["Gautama_Buddha"].items():
    if k < "202211":
        spliced[k] = v
pv["The_Buddha"] = spliced


def mean_views(article, start, end):
    m = [v for k, v in pv.get(article, {}).items() if start <= k <= end]
    return float(np.mean(m)) if m else np.nan


def clean_books(name):
    return [b for b in downloads.get(name, [])
            if not b["title"].lower().startswith("index of")]


rows = []
for name, trad, wiki, terms, (ftitle, fwiki) in ROSTER:
    books = clean_books(name)
    dl = sum(b["download_count"] for b in books)
    top = books[0] if books else None
    now = mean_views(wiki, "202412", "202511")
    rows.append({
        "philosopher": name, "tradition": trad,
        "pageviews_mo": now,
        "views_2016": mean_views(wiki, "201601", "201612"),
        "flagship": ftitle,
        "flagship_views_mo": mean_views(fwiki, "202412", "202511") if fwiki else np.nan,
        "editions": len(books), "downloads_30d": dl,
        "top_edition": top["title"] if top else None,
        "top_edition_downloads": top["download_count"] if top else 0,
        "top_share": top["download_count"] / dl if top and dl else np.nan,
    })
df = pd.DataFrame(rows)
df["work_person_ratio"] = df.flagship_views_mo / df.pageviews_mo
df["conv_per_1k"] = df.downloads_30d / df.pageviews_mo * 1000
df["views_growth"] = df.pageviews_mo / df.views_2016

fit = df[df.downloads_30d > 0].copy()
x, y = np.log10(fit.pageviews_mo), np.log10(fit.downloads_30d)
slope, intercept, r, p, se = stats.linregress(x, y)
fit["expected_downloads"] = 10 ** (intercept + slope * x)
fit["residual_ratio"] = fit.downloads_30d / fit.expected_downloads
df = df.merge(fit[["philosopher", "expected_downloads", "residual_ratio"]],
              on="philosopher", how="left").sort_values(
                  "downloads_30d", ascending=False)
df.to_csv(DATA / "funnel.csv", index=False)

pd.set_option("display.width", 230)
print(f"log-log fit downloads~pageviews: slope={slope:.2f} r={r:.2f} "
      f"p={p:.2g} n={len(fit)}")
print("\n=== FUNNEL (by downloads) ===")
print(df[["philosopher", "tradition", "pageviews_mo", "flagship_views_mo",
          "work_person_ratio", "editions", "downloads_30d", "conv_per_1k",
          "residual_ratio", "top_share", "views_growth"]].round(2)
      .to_string(index=False))

print("\n=== BY TRADITION ===")
g = df.groupby("tradition").agg(n=("philosopher", "count"),
                                pageviews=("pageviews_mo", "sum"),
                                downloads=("downloads_30d", "sum"))
g["conv_per_1k"] = g.downloads / g.pageviews * 1000
print(g.sort_values("downloads", ascending=False).round(1).to_string())

print("\n=== TOP EDITIONS ===")
for name, *_ in ROSTER:
    for b in clean_books(name)[:2]:
        print(f"{name:28s} {b['download_count']:7d}  {b['title'][:65]}")

# share-of-Wikipedia trends by tradition
print("\n=== SHARE OF WIKIPEDIA (views per million total, yearly) ===")
trad_of = {n: t for n, t, *_ in ROSTER}
years = ["2016", "2018", "2020", "2022", "2024", "2025"]
share = {}
for name, trad, wiki, terms, flagship in ROSTER:
    share[name] = {}
    for yr in years:
        months = [k for k in pv.get(wiki, {}) if k.startswith(yr)]
        if yr == "2025":
            months = [k for k in months if k <= "202511"]
        if months:
            share[name][yr] = (np.mean([pv[wiki][k] for k in months])
                               / np.mean([total_pv[k] for k in months]) * 1e6)
sdf = pd.DataFrame(share).T
sdf["tradition"] = [trad_of[i] for i in sdf.index]
sdf.to_csv(DATA / "share_yearly.csv")
print(sdf.groupby("tradition")[years].sum().round(1).to_string())
print("\nindividual share 2016 -> 2025:")
sdf["x"] = sdf["2025"] / sdf["2016"]
print(sdf.sort_values("x", ascending=False)[["2016", "2025", "x"]]
      .round(2).to_string())
