# Provenance

## DJ Mag Top 5 by year, 1997-2026 (`data/raw/djmag_top5_1997_2025.csv`)
- Source: https://en.wikipedia.org/wiki/DJ_Mag_Top_100_DJs, "Top 5 DJs - Voted publicly through magazine" table. Fetched 2026-12-02 by `src/01_fetch_djmag.py`.
- Cross-check: DJ Mag's own 2026 results article (Oct 7, 2026) confirms Guetta No. 1 (record sixth), Garrix No. 2, Anyma No. 3 (up 7), Alok No. 4, Dimitri Vegas & Like Mike No. 5.
- The 1991-1996 magazine-voted top 3 (`data/raw/djmag_top3_1991_1996.csv`) is saved for context; several years are "unknown" on Wikipedia and it is not used in the analysis.

## DJ Mag Top 100 Clubs and Festivals (`data/raw/djmag_clubs_top5.csv`, `data/raw/djmag_festivals_top5.csv`)
- Same Wikipedia page, "DJ Mag top Clubs" table (2006-2026) and the festivals top 5 table (2019, 2022-2026; 2020 results never published, 2021 no poll). Fetched by `src/01b_fetch_poll_tables.py`.

## Full DJ Mag Top 100 DJs 2026 (`data/raw/djmag_top100_2026.csv`)
- Source: https://www.technoairlines.com/blog/dj-mag-top-100-djs-2026-results, which republishes DJ Mag's full list with 2025 positions. Fetched 2026-12-02 by `src/01c_fetch_top100_2026.py`.
- Cross-checked position by position against an independent full list (thinkinelectronic.com); the only difference was an ellipsis character in "Fred again..".

## Nationalities
- Coded per artist from their Wikipedia page, in `src/02_analysis_djmag.py` (NATIONALITY dict). Anyma coded Italian (Matteo Milleri). Duos by shared home country.

## Beatport charts, snapshot 2026-12-02 (`data/raw/beatport_*_2026-12-02.txt`)
- Read from https://www.beatport.com/top-100, https://www.beatport.com/genre/techno/6/top-100, and https://www.beatport.com/genre/house/5/top-100 in a live browser on Dec 2, 2026. Direct curl access to beatport.com returns 403, so the charts were transcribed from the live pages: 100 tracks each, rank / artist / title / label / genre / BPM / key / length / release date.
- Note: the House chart is at /genre/house/5/top-100. The /genre/house/15/top-100 URL loads Progressive House and was not used.
- The Nov 21, 2026 Beatport Top 100 snapshot used for the turnover comparison is from build #75: `2026-11-21/the-release-glut/data/raw/beatport_top100_2026-11-21.csv`.
