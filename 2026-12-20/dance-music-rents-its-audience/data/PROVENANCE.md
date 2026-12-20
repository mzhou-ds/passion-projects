# Data provenance

Snapshot date: 2026-12-20.

| File | Source | Notes |
|---|---|---|
| `raw/kworb_artists_2026-12-20.html` | kworb.net/spotify/artists.html | Top 3,000 Spotify artists by lifetime streams. Columns: total, daily, as lead, solo, as feature (millions of streams). Cutoff 1,458M streams. |
| `raw/kworb_listeners_2026-12-20.html` | kworb.net/spotify/listeners.html | Top 2,500 artists by monthly listeners, with peak rank and peak listeners. |
| `raw/artist_pages/*.html` | kworb.net/spotify/artist/<id>_songs.html | One page per matched roster artist: summary block (streams/daily/track counts by credit type) plus per-track streams. Cached locally (gitignored, 17MB); parsed values are committed in `artist_pages.csv`. |
| `kworb_artists.csv` | parsed from the artists table | All 3,000 rows. |
| `roster_matched.csv` | `src/rosters.py` matched to Kworb | Curated genre rosters (328 acts) with match status. Unmatched acts are below the 1,458M-stream cutoff. |
| `artist_pages.csv` | parsed from cached artist pages | Track counts and top-1/5/10 concentration per artist. |
| `djmag_top100_2026.csv` | build #84 (2026-12-02) | DJ Mag Top 100 DJs 2026, copied from `2026-12-02/the-crown-never-changes-hands/data/top100_2026_clean.csv`. |
| `beatport_top100_2026-12-02.csv` | build #84 (2026-12-02) | Beatport overall Top 100 snapshot read from beatport.com in a live browser on 2026-12-02. |

Definitions (Kworb): "solo" streams come from tracks where the artist is
the only credited name. "As lead" includes co-billed lead credits, so
co-lead = lead minus solo. "As feature" is streams on tracks where
another artist leads. Lead + feature = total.

Kworb aggregates Spotify's public per-track stream counts. It is a
third-party aggregator, not Spotify itself; totals can lag and remix/
version credits follow Spotify's own artist-credit metadata. A duo or
group counts as one credited name, so a Chainsmokers-only track is
"solo" here. That convention flatters dance slightly, since dance has
more duos than the other rosters.
