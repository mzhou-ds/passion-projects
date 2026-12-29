# Provenance

Build #111, 2026-12-29. Age reference date 2026-12-29. DJ Mag poll ages are
taken at October of the poll year.

## Inputs (snapshots from earlier builds, copied into `data/inputs/`)

- `djmag_top5_1997_2026.csv` — DJ Mag Top 100 DJs poll, top 5 by year,
  1997–2026 (150 slots, 25 artists). Built in build #84
  (`2026-12-02/the-crown-never-changes-hands`) from Wikipedia's poll tables.
- `djmag_top100_2026.csv` — full DJ Mag Top 100 for 2026 with 2025 rank,
  movement and entry status. Also build #84.
- `roster_matched_2026-12-20.csv` — 328 curated big acts in six genres
  (dance 75, pop 53, hip-hop 51, Latin 50, country 50, rock 49) matched to
  Kworb's Spotify tables: lifetime streams, daily streams, monthly
  listeners, snapshot 2026-12-20. Built in build #102
  (`2026-12-20/dance-music-rents-its-audience`). Dance acts carry that
  build's pioneer / peak-edm / new-wave cohort labels. 314 of 328 acts
  matched Kworb stream data.

## Birth dates and career starts (Wikidata, fetched 2026-12-29)

`src/01_fetch_wikidata.py` resolves each of the 397 unique names across the
three inputs to a Wikidata entity via `wbsearchentities`, fetches candidate
entities with `wbgetentities`, and scores candidates on exact label/alias
match, instance-of (human Q5 / musical group), presence of a birth or
founding date, musical description, and sitelink count. Properties used:
date of birth P569, inception P571, work period start P2031, member of
P527 (for group member ages), sex or gender P21, country of citizenship
P27, aliases.

Result: 387 of 397 names have a birth or founding date, 364 have a person
age. The audit trail (chosen QID, label, description, score, runner-up
score) is `data/artist_ages.csv`.

Manual overrides, added after reading audit rows where the scorer picked a
wrong entity (verified against Wikipedia pageprops or candidate
descriptions): Drake, FISHER, GORDO, Josh Baker, Muse, NAV,
Louis The Child, Gunna, CHRIS STASSY, Luis R Conriquez, Marnik,
Sub Zero Project, Lucas & Steve, Prospa, The Martinez Brothers, Liu.
One birth date is corrected: Honey Dijon, Wikidata 1950, Wikipedia and
press profiles 1968; the corrected date is used and flagged in the fetch
script.

Raw API responses are cached under `data/raw/` during the fetch (about
123 MB) and are not committed; rerunning the fetch regenerates them. The
committed `data/artist_ages.csv` is the snapshot behind every number in
the README.

## Definitions

- **Person age**: 2026-12-29 minus birth date. For groups, the mean of
  member birth dates where Wikidata lists members (P527) with birth
  dates; otherwise missing. Duos Wikidata does not decompose (W&W,
  Bassjackers, ARTBAT and similar) have no person age.
- **Act age**: birth date for humans, inception (founding) date for
  groups. Used only where stated; never mixed with person age in one
  statistic.
- **Solo act**: entity is a human (Q5). Cross-genre solo comparisons
  exclude rock, whose roster contains only four solo acts.
- **Stream-weighted median age**: the age at which cumulative streams,
  sorted by act age, reach half the genre total. Computed on solo acts
  with Kworb data.
- **Career years / age at start**: from work period start (P2031), which
  Wikidata records inconsistently across genres; read as approximate.
- Bootstrap CIs use 4,000 resamples, seed 42.

## Known limitations

- Roster is a curated headline class, not a census of working DJs.
- 15 of 100 Top 100 acts have no person age; sensitivity bounds in the
  README put the median between 37 and 39 under extreme fills.
- Wikidata birth dates can be wrong for less-documented acts; one clear
  error was found and corrected, others may remain at year precision.
- Kworb is a third-party aggregator; daily streams are a single-day
  snapshot (2026-12-20).
- Deceased acts remain in the roster where catalogs still stream
  (mainly country: Johnny Cash, Dolly Parton).
