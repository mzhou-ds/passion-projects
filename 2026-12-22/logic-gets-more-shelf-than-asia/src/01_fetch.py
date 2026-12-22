"""Fetch the SEP census.

Three pages from plato.stanford.edu (contents, chronological list, projected
contents). SEP robots.txt asks for a 5 second crawl delay, so we never crawl
entry pages. Entry word counts and current-version dates come from the
Hugging Face mirror of SEP PDF extracts (johnnyboycurtis/
stanford_encyclopedia_of_philosophy), streamed once and reduced to a summary.
Demand (Wikipedia pageviews) comes from the Wikimedia REST API.

Set SEP_CACHE to a directory holding contents.html / published.html /
projected.html / sep_hf.csv to reuse a previous download.
"""
import csv
import html
import os
import re
import sys
import time

import pandas as pd
import requests

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(ROOT, "data")
CACHE = os.environ.get("SEP_CACHE", os.path.join(DATA, "cache"))
os.makedirs(DATA, exist_ok=True)
os.makedirs(CACHE, exist_ok=True)
H = {"User-Agent": "Mozilla/5.0 (research; musing-with-mike; SEP census)"}
csv.field_size_limit(10**9)


def get_page(name, url):
    path = os.path.join(CACHE, name)
    if os.path.exists(path):
        return open(path, encoding="utf-8", errors="replace").read()
    r = requests.get(url, headers=H, timeout=60)
    r.raise_for_status()
    open(path, "w", encoding="utf-8").write(r.text)
    time.sleep(5)  # respect SEP crawl-delay
    return r.text


def clean(x):
    return html.unescape(re.sub(r"<[^>]+>", "", x)).strip()


def main():
    published = get_page("published.html", "https://plato.stanford.edu/published.html")
    contents = get_page("contents.html", "https://plato.stanford.edu/contents.html")
    projected = get_page(
        "projected.html", "https://plato.stanford.edu/projected-contents.html"
    )

    # Chronological list: one row per entry, date the topic first appeared.
    pub = pd.DataFrame(
        re.findall(
            r'href="https://plato\.stanford\.edu/entries/([^"/]+)/">'
            r"<strong>(.*?)</strong></a> \[<em>(.*?)</em>\]",
            published,
            re.S,
        ),
        columns=["slug", "title", "orig_date"],
    )
    # Table of contents: author byline per entry.
    con = pd.DataFrame(
        re.findall(
            r'href="entries/([^"/]+)/"><strong>(.*?)</strong></a>\s*\((.*?)\)',
            contents,
            re.S,
        ),
        columns=["slug", "title_c", "authors"],
    )
    for df in (pub, con):
        for c in df.columns:
            df[c] = df[c].map(clean)
    pub["orig_date"] = pd.to_datetime(pub.orig_date)
    df = pub.merge(con[["slug", "authors"]], on="slug", how="left")
    assert df.slug.is_unique, "duplicate slugs in chronological list"
    print(f"SEP entries: {len(df)}")

    # Projected table of contents: assigned but not yet published entries are
    # list items with an author in parentheses and no entry link. Cross
    # references ("see X") are dropped. Some items are sub-entries whose
    # parent heading is lost in this flat parse; they are kept and flagged
    # in the README as a lower bound.
    unwritten = []
    for item in re.findall(r"<li>(.*?)</li>", projected, re.S):
        txt = clean(re.sub(r"\s+", " ", item))
        if "entries/" in item or re.search(r"[—–-] see ", txt):
            continue
        m = re.match(r"^(.*) \(([^()]*)\)$", txt)
        if m:
            unwritten.append({"projected_title": m.group(1), "assigned_author": m.group(2)})
    unw = pd.DataFrame(unwritten).drop_duplicates()
    unw.to_csv(os.path.join(DATA, "projected_unwritten.csv"), index=False)
    print(f"projected unwritten (assigned): {len(unw)}")

    # Hugging Face mirror: stream the 213MB CSV, keep only per-entry summary.
    hf_path = os.path.join(CACHE, "sep_hf.csv")
    if not os.path.exists(hf_path):
        url = (
            "https://huggingface.co/datasets/johnnyboycurtis/"
            "stanford_encyclopedia_of_philosophy/resolve/main/"
            "stanford_encyclopedia_of_philosophy.csv"
        )
        with requests.get(url, stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(hf_path, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
    rows = []
    with open(hf_path, newline="", encoding="utf-8", errors="replace") as f:
        for row in csv.DictReader(f):
            t = row["contents"] or ""
            u = re.search(r"plato\.stanford\.edu/archives/([a-z]+\d{4})/entries/([^/\s]+)/", t)
            if not u:
                continue
            m = re.search(
                r"First published ([^;\n]+?)(?:; substantive revision ([^\n]+))?\n", t
            )
            rows.append(
                {
                    "slug": u.group(2),
                    "archive_edition": u.group(1),
                    "words": len(t.split()),
                    "curr_date": m.group(1).strip() if m else "",
                    "rev_date": (m.group(2) or "").strip() if m else "",
                }
            )
    hf = pd.DataFrame(rows).drop_duplicates("slug")
    hf["curr_date"] = pd.to_datetime(hf.curr_date, errors="coerce")
    hf["rev_date"] = pd.to_datetime(hf.rev_date, errors="coerce")
    df = df.merge(hf, on="slug", how="left")
    print(f"matched mirror word counts: {df.words.notna().sum()} / {len(df)}")
    df.to_csv(os.path.join(DATA, "entries.csv"), index=False)

    # Demand roster: monthly human pageviews, Dec 2025 to Nov 2026.
    roster = {
        "Plato": "plato", "Aristotle": "aristotle", "Socrates": "socrates",
        "Immanuel Kant": "kant", "David Hume": "hume", "René Descartes": "descartes",
        "John Locke": "locke", "John Stuart Mill": "mill",
        "Friedrich Nietzsche": "nietzsche", "Karl Marx": "marx",
        "Baruch Spinoza": "spinoza", "Jean-Jacques Rousseau": "rousseau",
        "Voltaire": "voltaire", "Arthur Schopenhauer": "schopenhauer",
        "Søren Kierkegaard": "kierkegaard", "William James": "james",
        "Ralph Waldo Emerson": "emerson", "Henry David Thoreau": "thoreau",
        "Marcus Aurelius": "marcus-aurelius", "Epictetus": "epictetus",
        "Seneca the Younger": "seneca", "Niccolò Machiavelli": "machiavelli",
        "Confucius": "confucius", "Laozi": "laozi", "Zhuangzi": "zhuangzi",
        "Mencius": "mencius", "The Buddha": "buddha", "Sun Tzu": None,
        "Gottlob Frege": "frege", "Bertrand Russell": "russell",
        "Rudolf Carnap": "carnap", "Philosophical analysis": "analysis",
        "Game theory": "game-theory", "Evolution": "evolution",
    }
    out = []
    for article, slug in roster.items():
        url = (
            "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
            f"en.wikipedia/all-access/user/{requests.utils.quote(article, safe='')}"
            "/monthly/2025120100/2026110100"
        )
        r = requests.get(url, headers=H, timeout=60)
        views = [i["views"] for i in r.json().get("items", [])] if r.ok else []
        out.append(
            {
                "article": article,
                "slug": slug,
                "pageviews_mo": sum(views) / len(views) if views else None,
                "months": len(views),
            }
        )
        print(article, out[-1]["pageviews_mo"])
    pd.DataFrame(out).to_csv(os.path.join(DATA, "demand_roster.csv"), index=False)


if __name__ == "__main__":
    sys.exit(main())
