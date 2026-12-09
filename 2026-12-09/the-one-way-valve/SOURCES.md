# Sources

## Canada

Statistics Canada, table 17-10-0147-01, "First names at birth by sex
at birth, selected indicators", from the Canadian Vital Statistics
Birth database and Retraite Québec's list of baby names. Full-table
download: https://www150.statcan.gc.ca/n1/tbl/csv/17100147-eng.zip
Table page: https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1710014701

Coverage used here: 1991 to 2024, Canada as a whole (the table has no
provincial split), Frequency indicator only. Names given to fewer
than five babies in a year and sex are suppressed in the source, so
recorded babies run below total births. Shares are computed over
recorded babies.

## United States

Social Security Administration baby-name files (national and by
state), public domain. The SSA site blocks this machine, so the files
were pulled from the Hugging Face mirror of the same SSA release:

- https://huggingface.co/datasets/nkrishnaswami/us-ssa-baby-names-national
- https://huggingface.co/datasets/nkrishnaswami/us-ssa-baby-names-states

The mirror's ETL is at https://github.com/nkrishnaswami/babynames and
documents that the data comes from the SSA "Beyond the Top 1000 Names"
files. SSA suppresses names given to fewer than five babies in a year,
sex and place, the same threshold as StatCan. State data is used for
1995, 2005, 2015 and 2024, 50 states plus DC (Puerto Rico and other
territories excluded).

## Matching

Names are matched on an uppercase key with accents, hyphens,
apostrophes and spaces stripped. Counts for accent variants of the
same key are summed within each country. Letter-level spelling
variants (Catherine/Katherine, Muhammad/Mohamed) are kept separate,
as both agencies count them.

## Caveats

- Suppression floors differ in per-capita terms. Five babies is a
  bigger share of Canadian births than of American births, so the
  Canadian tail is slightly more censored. Ratio calculations add 2.5
  pseudo-babies to each side to avoid treating suppressed as zero.
  If anything, this understates Canadian distinctiveness.
- Canada is national only. Quebec cannot be split out of these
  numbers, so the French contribution is identified from the names
  themselves, not from geography.
- Shares use recorded babies as the denominator in both countries,
  which keeps the comparison like for like.
