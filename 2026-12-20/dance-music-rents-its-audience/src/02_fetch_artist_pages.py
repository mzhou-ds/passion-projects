"""Fetch Kworb artist pages for every matched roster artist.

Each page carries a summary block (total / as lead / solo / as feature:
streams, daily streams, track counts) and the artist's track list with
per-track lifetime and daily streams. From that we derive catalog
concentration (top-1/5/10 track share) and the solo-track vs
solo-stream gap: solo tracks exist in the catalog, they just do not
collect the streams.

Pages are cached under data/raw/artist_pages/ and paced at 0.25s.
"""
import csv
import os
import re
import time

import requests

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CACHE = os.path.join(BASE, "data", "raw", "artist_pages")
HEADERS = {"User-Agent": "Mozilla/5.0 (research; Musing with Mike build #102)"}


def num(s):
    s = s.replace(",", "").strip()
    return float(s) if s not in ("", "-") else 0.0


def parse_page(html):
    """Return summary dict + list of (title, streams, daily)."""
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text)
    m = re.search(
        r"Total As lead Solo As feature \(\*\) Streams "
        r"([\d,]+) ([\d,]+) ([\d,]+) ([\d,]+) Daily "
        r"([\d,]+) ([\d,]+) ([\d,]+) ([\d,]+) Tracks "
        r"([\d,]+) ([\d,]+) ([\d,]+) ([\d,]+)", text)
    summary = {}
    if m:
        g = [num(x) for x in m.groups()]
        summary = {
            "page_streams": g[0], "page_lead": g[1], "page_solo": g[2],
            "page_feature": g[3], "page_daily": g[4],
            "tracks_total": g[8], "tracks_lead": g[9],
            "tracks_solo": g[10], "tracks_feature": g[11],
        }
    songs = []
    for row in re.findall(r"<tr>(.*?)</tr>", html, re.S):
        cells = [re.sub(r"<[^>]+>", "", c).strip()
                 for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)]
        # song rows: [title, streams, daily] with numeric streams
        if len(cells) == 3 and re.fullmatch(r"[\d,]+", cells[1] or ""):
            songs.append((cells[0], num(cells[1]), num(cells[2])))
    return summary, songs


def main():
    os.makedirs(CACHE, exist_ok=True)
    with open(os.path.join(BASE, "data", "roster_matched.csv"),
              encoding="utf-8") as f:
        roster = [r for r in csv.DictReader(f) if r["in_top3000"] == "True"]
    print(f"{len(roster)} matched artists")
    out_rows = []
    for i, r in enumerate(roster, 1):
        slug = r["artist_page"].split("/")[-1].replace("_songs.html", "")
        cache = os.path.join(CACHE, slug + ".html")
        if os.path.exists(cache):
            html = open(cache, encoding="utf-8").read()
        else:
            resp = requests.get("https://kworb.net" + r["artist_page"],
                                headers=HEADERS, timeout=60)
            resp.raise_for_status()
            resp.encoding = "utf-8"
            html = resp.text
            with open(cache, "w", encoding="utf-8") as f:
                f.write(html)
            time.sleep(0.25)
        summary, songs = parse_page(html)
        songs_sorted = sorted(songs, key=lambda s: -s[1])
        total = summary.get("page_streams", 0)
        row = {"genre": r["genre"], "cohort": r["cohort"],
               "artist": r["artist"], "n_songs_listed": len(songs)}
        row.update(summary)
        if total and songs_sorted:
            for k in (1, 5, 10):
                row[f"top{k}_share"] = (
                    sum(s[1] for s in songs_sorted[:k]) / total)
            row["top_song"] = songs_sorted[0][0]
            row["top_song_streams"] = songs_sorted[0][1]
        out_rows.append(row)
        if i % 50 == 0:
            print(f"  {i}/{len(roster)}")
    fields = ["genre", "cohort", "artist", "n_songs_listed",
              "page_streams", "page_lead", "page_solo", "page_feature",
              "page_daily", "tracks_total", "tracks_lead", "tracks_solo",
              "tracks_feature", "top1_share", "top5_share", "top10_share",
              "top_song", "top_song_streams"]
    with open(os.path.join(BASE, "data", "artist_pages.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(out_rows)
    bad = [r["artist"] for r in out_rows if not r.get("page_streams")]
    print(f"wrote data/artist_pages.csv ({len(out_rows)} rows); "
          f"unparsed summaries: {bad}")


if __name__ == "__main__":
    main()
