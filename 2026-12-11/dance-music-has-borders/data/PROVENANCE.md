# Provenance

Snapshot date: 2026-12-11 (fetched ~06:15-06:35 PST).

## Sources

- iTunes top-songs RSS: `https://itunes.apple.com/{cc}/rss/topsongs/limit=100/genre={id}/json`
  Genre IDs: Dance 17, Pop 14, Hip-Hop/Rap 18, Country 6; all-genre omits the genre segment.
  49 storefronts sampled (see `src/countries.py`). Korea (`kr`) returns no entries;
  48 storefronts have a dance chart. Chart depth varies: dance 60-100 entries,
  hip-hop 19-81 (median ~43).
- Apple Music most-played: `https://rss.applemarketingtools.com/api/v2/{cc}/music/most-played/100/songs.json`
  All 49 storefronts returned 100 entries.

Raw JSON cached verbatim in `data/raw/` (294 files). Fetch script is cache-first,
so reruns do not refetch and the snapshot is stable.

## Parsing notes

- Track identity is Apple track ID (`im:id` / `id`). Same recording, same ID across
  storefronts. Edits/remixes are distinct IDs.
- iTunes release-date labels are localized in some storefronts (e.g. `2026年12月10日`
  in jp/tw/hk); the parser normalizes those. 4.8% of dance slots still have an
  unparsed or missing release date and are excluded from age stats.
- Region / primary-language coding in `src/countries.py` is hand-coded and coarse,
  used only for the pair regression.
