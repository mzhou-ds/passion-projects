"""Resolve every artist name in the three input snapshots to a Wikidata entity
and pull birth date (P569), inception (P571), work-period start (P2031),
gender (P21), country of citizenship (P27), members (P527) and aliases.

Inputs are snapshots committed with earlier builds:
  data/inputs/roster_matched_2026-12-20.csv  (build #102: 328 acts, 6 genres,
                                               Kworb Spotify streams)
  data/inputs/djmag_top5_1997_2026.csv       (build #84: DJ Mag top 5 panel)
  data/inputs/djmag_top100_2026.csv          (build #84: DJ Mag Top 100 2026)

Resolution: wbsearchentities per name, then wbgetentities for the candidate
QIDs (batched 50 at a time). Candidates are scored on exact label/alias match,
musical description, instance-of (human / musical group), presence of a birth
or inception date, and sitelink count. The full audit trail (chosen QID, label,
description, score, runner-up) lands in data/artist_ages.csv so every match
can be eyeballed. Raw API responses are cached in data/raw/ and reused on
rerun, so the fetch is a no-op once complete.

Manual overrides (name -> QID) live in OVERRIDES below; each was added after
reading the audit row for that name.
"""
import hashlib
import json
import math
import os
import re
import time
import unicodedata

import pandas as pd
import requests

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RAW = os.path.join(BASE, "data", "raw")
HEADERS = {"User-Agent": "MusingWithMike/1.0 research (michaelzhou96@gmail.com)"}
API = "https://www.wikidata.org/w/api.php"

# name -> QID, filled in after auditing data/artist_ages.csv
OVERRIDES = {
    # verified via Wikipedia pageprops / candidate descriptions, 2026-12-29
    "Drake": "Q33240", "FISHER": "Q59539013", "GORDO": "Q22001369",
    "Josh Baker": "Q140658024", "Muse": "Q22151", "NAV": "Q28831246",
    "Louis The Child": "Q25345325", "Gunna": "Q55613105",
    "CHRIS STASSY": "Q125928984", "Luis R Conriquez": "Q124004728",
    "Marnik": "Q65400288", "Sub Zero Project": "Q55073852",
    "Lucas & Steve": "Q24849203", "Prospa": "Q106969501",
    "The Martinez Brothers": "Q20687342", "Liu": "Q48878312",
}

# Wikidata birth dates that are wrong against the artist's Wikipedia article
DOB_OVERRIDES = {
    # Wikidata says 1950; Wikipedia and press profiles say born 1968
    "Honey Dijon": "+1968-06-21T00:00:00Z",
}

MUSIC_WORDS = [
    "singer", "rapper", "dj", "disc jockey", "musician", "band", "duo",
    "producer", "songwriter", "vocalist", "group", "artist", "record",
    "electronic", "hip hop", "rock", "pop", "country", "latin", "reggaeton",
    "composer", "performer", "trio", "quartet", "guitarist", "drummer",
]
BAD_WORDS = ["discography", "film", "album", "episode", "song by", "novel",
             "football", "politician", "village", "river", "pro gamer", "cricketer"]


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def load_names():
    roster = pd.read_csv(os.path.join(BASE, "data/inputs/roster_matched_2026-12-20.csv"))
    top5 = pd.read_csv(os.path.join(BASE, "data/inputs/djmag_top5_1997_2026.csv"))
    top100 = pd.read_csv(os.path.join(BASE, "data/inputs/djmag_top100_2026.csv"))
    names = set(roster.roster_name) | set(top5.artist) | set(top100.artist)
    return sorted(names)


def cached_json(path, fetch):
    if os.path.exists(path):
        return json.load(open(path))
    data = fetch()
    json.dump(data, open(path, "w"), ensure_ascii=False)
    time.sleep(0.15)
    return data


def search(name):
    def go():
        r = requests.get(API, params={
            "action": "wbsearchentities", "search": name, "language": "en",
            "format": "json", "limit": 10}, headers=HEADERS, timeout=30)
        r.raise_for_status()
        return r.json()
    slug = re.sub(r"[^A-Za-z0-9]+", "_", name)[:80]
    return cached_json(os.path.join(RAW, f"search_{slug}.json"), go)


def get_entities(qids):
    """Fetch entities in batches of 50, cached per batch file keyed by hash."""
    out = {}
    todo = [q for q in qids]
    for i in range(0, len(todo), 50):
        batch = todo[i:i + 50]
        key = hashlib.md5("|".join(batch).encode()).hexdigest()[:12]
        path = os.path.join(RAW, f"entities_{key}.json")

        def go(batch=batch):
            r = requests.get(API, params={
                "action": "wbgetentities", "ids": "|".join(batch),
                "props": "labels|aliases|descriptions|claims|sitelinks",
                "languages": "en", "format": "json"},
                headers=HEADERS, timeout=60)
            r.raise_for_status()
            return r.json()

        data = cached_json(path, go)
        out.update(data.get("entities", {}))
    return out


def claim_values(ent, prop):
    vals = []
    for c in ent.get("claims", {}).get(prop, []):
        snak = c.get("mainsnak", {})
        if snak.get("snaktype") != "value":
            continue
        v = snak["datavalue"]["value"]
        if isinstance(v, dict) and "id" in v:
            vals.append(v["id"])
        elif isinstance(v, dict) and "time" in v:
            vals.append(v["time"])
        elif isinstance(v, dict) and "text" in v:
            vals.append(v["text"])
        else:
            vals.append(v)
    return vals


def first_date(ent, prop):
    vals = claim_values(ent, prop)
    dates = [v for v in vals if isinstance(v, str) and re.match(r"\+?\d{4}-", v)]
    return min(dates) if dates else None


def score_candidate(name, cand, ent):
    label = ent.get("labels", {}).get("en", {}).get("value", cand.get("label", ""))
    aliases = [a["value"] for a in ent.get("aliases", {}).get("en", [])]
    desc = (ent.get("descriptions", {}).get("en", {}).get("value", "")
            or cand.get("description", "")).lower()
    types = claim_values(ent, "P31")
    score = 0.0
    if norm(label) == norm(name):
        score += 50
    elif any(norm(a) == norm(name) for a in aliases):
        score += 42
    elif norm(name) in norm(label) or norm(label) in norm(name):
        score += 15
    if "Q5" in types:
        score += 20
    if any(t in types for t in ["Q215380", "Q5741069", "Q2088357", "Q2442345"]):
        score += 20
    if first_date(ent, "P569") or first_date(ent, "P571"):
        score += 20
    if any(w in desc for w in MUSIC_WORDS):
        score += 15
    if any(w in desc for w in BAD_WORDS):
        score -= 30
    score += min(12.0, 3.0 * math.log10(1 + len(ent.get("sitelinks", {}))))
    return score, label, aliases, desc, types


def main():
    os.makedirs(RAW, exist_ok=True)
    names = load_names()
    print(f"{len(names)} unique names")

    searches = {}
    all_qids = set()
    for name in names:
        if name in OVERRIDES:
            all_qids.add(OVERRIDES[name])
            searches[name] = {"search": [{"id": OVERRIDES[name]}]}
            continue
        s = search(name)
        searches[name] = s
        for c in s.get("search", []):
            all_qids.add(c["id"])
    print(f"{len(all_qids)} candidate QIDs")

    entities = get_entities(sorted(all_qids))
    print(f"{len(entities)} entities fetched")

    # second pass: members of chosen groups, for mean member birth year
    chosen = {}
    for name in names:
        cands = searches[name].get("search", [])
        scored = []
        for c in cands:
            ent = entities.get(c["id"])
            if not ent or "missing" in ent:
                continue
            s, label, aliases, desc, types = score_candidate(name, c, ent)
            scored.append((s, c["id"], label, aliases, desc, types, ent))
        scored.sort(key=lambda x: -x[0])
        chosen[name] = scored

    member_qids = set()
    for name, scored in chosen.items():
        if scored:
            member_qids.update(claim_values(scored[0][6], "P527"))
    member_entities = get_entities(sorted(member_qids - set(entities)))
    entities.update(member_entities)
    print(f"{len(member_qids)} member QIDs")

    # labels for gender / country QIDs
    ref_qids = set()
    for name, scored in chosen.items():
        if scored:
            ref_qids.update(claim_values(scored[0][6], "P21"))
            ref_qids.update(claim_values(scored[0][6], "P27"))
    ref_entities = get_entities(sorted(ref_qids - set(entities)))
    entities.update(ref_entities)

    def label_of(qid):
        return entities.get(qid, {}).get("labels", {}).get("en", {}).get("value", qid)

    rows = []
    for name in names:
        scored = chosen[name]
        if not scored:
            rows.append({"name": name, "qid": None, "match_score": 0})
            continue
        s, qid, label, aliases, desc, types, ent = scored[0]
        runner = scored[1][0] if len(scored) > 1 else None
        members = claim_values(ent, "P527")
        member_dobs = []
        for m in members:
            d = first_date(entities.get(m, {}), "P569")
            if d:
                member_dobs.append(d)
        rows.append({
            "name": name,
            "qid": qid,
            "wikidata_label": label,
            "description": desc,
            "match_score": round(s, 1),
            "runner_up_score": round(runner, 1) if runner is not None else None,
            "is_human": "Q5" in types,
            "is_group": any(t in types for t in
                            ["Q215380", "Q5741069", "Q2088357", "Q2442345"]),
            "dob": DOB_OVERRIDES.get(name, first_date(ent, "P569")),
            "inception": first_date(ent, "P571"),
            "work_start": first_date(ent, "P2031"),
            "gender": ";".join(label_of(g) for g in claim_values(ent, "P21")),
            "citizenship": ";".join(label_of(c) for c in claim_values(ent, "P27")),
            "n_aliases": len(aliases),
            "aliases": "; ".join(aliases[:12]),
            "n_members": len(members),
            "member_dobs": ";".join(member_dobs),
            "sitelinks": len(ent.get("sitelinks", {})),
            "override": name in OVERRIDES,
        })

    df = pd.DataFrame(rows)
    out = os.path.join(BASE, "data", "artist_ages.csv")
    df.to_csv(out, index=False)
    has_date = df.dob.notna() | df.inception.notna()
    print(f"wrote {out}: {len(df)} rows, {has_date.sum()} with dob/inception")
    print(df[~has_date][["name", "wikidata_label", "description",
                          "match_score"]].to_string())


if __name__ == "__main__":
    main()
