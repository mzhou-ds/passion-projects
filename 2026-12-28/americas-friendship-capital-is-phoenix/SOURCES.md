# Sources

All accessed 2026-12-28.

1. **Meta Social Connectedness Index**, via the Humanitarian Data Exchange
   (CC0): https://data.humdata.org/dataset/social-connectedness-index
   - `us_counties.csv` — county-to-county SCI pairs (5-digit FIPS).
   - `country.csv` — country-to-country SCI pairs (ISO2).
   - `gadm1.csv` — GADM 4.1 level-1 region pairs (states/provinces);
     filtered to Canada/US rows in `fetch_data.py`.
   SCI definition: connections between two geographies divided by the product
   of their Facebook user counts, rescaled. See Bailey et al. (2018),
   "Social Connectedness: Measurement, Determinants, and Effects",
   Journal of Economic Perspectives 32(3).
2. **Census 2024 Gazetteer**, county centroids and land area:
   https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_counties_national.zip
3. **Census county population estimates 2020-2024** (population, growth,
   domestic/international migration components):
   https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/counties/totals/co-est2024-alldata.csv
4. **County Health Rankings 2025 analytic data** (median household income,
   some college, % rural, % 65+, unemployment):
   https://www.countyhealthrankings.org/sites/default/files/media/document/analytic_data2025.csv
5. **County GeoJSON** for maps (Plotly datasets mirror of Census shapes;
   pre-2022 Connecticut counties, hence blank CT on maps):
   https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json

Notes:
- GADM 4.1 level-1 codes are alphabetical within country, with DC included
  in the USA list (USA.9_1 = District of Columbia, USA.27_1 = Montana).
  The mapping used is in `src/analysis.py` and was verified against known
  adjacency patterns (e.g. New Brunswick's top US state is Maine,
  Saskatchewan's are North Dakota/Montana/South Dakota).
- SCI is rescaled separately in each file, so values are compared only
  within a file, never across county/GADM1/country files.
