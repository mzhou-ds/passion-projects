"""Fetch every Wikidata entity tagged occupation=philosopher (Q4964182).

Three SPARQL pulls (core fields, occupation pairs, birth/death coordinates)
plus English labels for the most common occupations and the most-linked
philosophers. Raw CSVs land in data/raw/ (not committed; ~24 MB).
No API key needed. Wikidata Query Service, queried 2026-12-31.
"""
import json
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "passion-projects-research/1.0 (github mzhou-ds)"}
SPARQL = "https://query.wikidata.org/sparql"

QUERIES = {
    "core.csv": """SELECT ?item ?birth ?death ?bcountry ?dcountry ?sitelinks ?gender WHERE {
      ?item wdt:P106 wd:Q4964182; wikibase:sitelinks ?sitelinks.
      OPTIONAL { ?item wdt:P569 ?birth. }
      OPTIONAL { ?item wdt:P570 ?death. }
      OPTIONAL { ?item wdt:P19/wdt:P17 ?bcountry. }
      OPTIONAL { ?item wdt:P20/wdt:P17 ?dcountry. }
      OPTIONAL { ?item wdt:P21 ?gender. } }""",
    "occ.csv": """SELECT ?item ?occ WHERE {
      ?item wdt:P106 wd:Q4964182; wdt:P106 ?occ. }""",
    "coords.csv": """SELECT ?item ?bcoord ?dcoord WHERE {
      ?item wdt:P106 wd:Q4964182.
      OPTIONAL { ?item wdt:P19/wdt:P625 ?bcoord. }
      OPTIONAL { ?item wdt:P20/wdt:P625 ?dcoord. } }""",
}


def fetch_labels(qids):
    labels = {}
    for i in range(0, len(qids), 50):
        r = requests.get(
            "https://www.wikidata.org/w/api.php",
            params={"action": "wbgetentities", "ids": "|".join(qids[i:i + 50]),
                    "props": "labels", "languages": "en", "format": "json"},
            headers=UA, timeout=60)
        r.raise_for_status()
        labels.update({k: v.get("labels", {}).get("en", {}).get("value", k)
                       for k, v in r.json()["entities"].items()})
        time.sleep(0.5)
    return labels


def main():
    for fname, q in QUERIES.items():
        r = requests.get(SPARQL, params={"query": q},
                         headers={**UA, "Accept": "text/csv"}, timeout=180)
        r.raise_for_status()
        (RAW / fname).write_bytes(r.content)
        print(fname, len(r.content), "bytes")

    occ = pd.read_csv(RAW / "occ.csv")
    occ["oq"] = occ.occ.str.split("/").str[-1]
    core = pd.read_csv(RAW / "core.csv")
    core["qid"] = core.item.str.split("/").str[-1]
    top_philosophers = (core.groupby("qid").sitelinks.first()
                        .nlargest(60).index.tolist())
    labels = fetch_labels(occ.oq.value_counts().head(200).index.tolist()
                          + top_philosophers)
    json.dump(labels, open(ROOT / "data" / "labels.json", "w"), indent=0)
    print("labels:", len(labels))


if __name__ == "__main__":
    main()
