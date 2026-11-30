"""Parse the StatCan 98-10-0338-01 extract (ethnic/cultural origin x generation
status) into tidy tables for analysis.

Source: Statistics Canada, 2021 Census, table 98-10-0338-01
"Ethnic or cultural origin by generation status: Canada, provinces and
territories, census metropolitan areas and census agglomerations with parts".
Full-table CSV: https://www150.statcan.gc.ca/n1/tbl/csv/98100338-eng.zip
(archived in data/ as statcan_98100338.zip; the 8.2 GB CSV is filtered with
grep to the 14 origins used here -> data/origins_extract.csv).

Key semantics (from the table's metadata):
- Each row is one (geography, generation, age, gender, origin) cell.
- "Total - Single and multiple ethnic or cultural origin responses" counts
  every person who reported that origin (alone or with others).
- "Single ..." counts people who reported ONLY that origin.
- "Multiple ..." counts people who reported that origin PLUS at least one
  other origin. Hyphenation rate for an origin = Multiple / Total.
- Generation status: First = born outside Canada; Second = born in Canada
  to at least one immigrant parent; Third or more = born in Canada to
  Canadian-born parents.
- Universe: persons in private households, 2021 Census 25% sample data.
  Counts are randomly rounded to multiples of 5 (standard census practice).
"""
import pandas as pd

GEOS = [
    "Canada",
    "Toronto (CMA), Ont.",
    "Vancouver (CMA), B.C.",
    "Montréal (CMA), Que.",
    "Calgary (CMA), Alta.",
    "Edmonton (CMA), Alta.",
    "Ottawa - Gatineau (CMA), Ont./Que.",
    "Winnipeg (CMA), Man.",
]
GEO_SHORT = {
    "Canada": "Canada",
    "Toronto (CMA), Ont.": "Toronto",
    "Vancouver (CMA), B.C.": "Vancouver",
    "Montréal (CMA), Que.": "Montreal",
    "Calgary (CMA), Alta.": "Calgary",
    "Edmonton (CMA), Alta.": "Edmonton",
    "Ottawa - Gatineau (CMA), Ont./Que.": "Ottawa-Gatineau",
    "Winnipeg (CMA), Man.": "Winnipeg",
}
ORIGINS = [
    "Chinese", "Filipino", "Japanese", "Korean", "Vietnamese",
    "Indian (India)", "Italian", "German", "Irish",
    "Canadian", "Québécois", "Hong Konger", "Taiwanese",
    "Total - Ethnic or cultural origin",
]
AGE_GROUPS = [
    "0 to 14 years", "15 to 24 years", "25 to 34 years", "35 to 44 years",
    "45 to 54 years", "55 to 64 years", "65 to 74 years", "75 years and over",
]
GENS = ["First generation", "Second generation", "Third generation or more"]

TOTAL_COL = "Ethnic or cultural origin: Single or multiple response indicator (3):Total - Single and multiple ethnic or cultural origin responses[1]"
SINGLE_COL = "Ethnic or cultural origin: Single or multiple response indicator (3):Single ethnic or cultural origin responses[2]"
MULTI_COL = "Ethnic or cultural origin: Single or multiple response indicator (3):Multiple ethnic or cultural origin responses[3]"


def load():
    df = pd.read_csv("data/origins_extract.csv", low_memory=False)
    df.columns = [c.replace("\ufeff", "") for c in df.columns]
    df = df.rename(columns={
        "Generation status (4)": "generation",
        "Age (15C)": "age",
        "Gender (3)": "gender",
        "Statistics (3)": "statistics",
        "Ethni.c or cultural origin (530)": "origin",
        TOTAL_COL: "total",
        SINGLE_COL: "single",
        MULTI_COL: "multiple",
    })
    df = df[df["statistics"] == "Count"]
    df = df[df["gender"] == "Total - Gender"]
    df = df[df["GEO"].isin(GEOS)]
    df = df[df["origin"].isin(ORIGINS)]
    df["geo"] = df["GEO"].map(GEO_SHORT)
    for c in ["total", "single", "multiple"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
    return df[["geo", "generation", "age", "origin", "total", "single", "multiple"]]


def main():
    df = load()
    print("rows:", len(df), "| geos:", sorted(df.geo.unique()))
    print("origins:", sorted(df.origin.unique()))
    print("generations:", sorted(df.generation.unique()))
    print("ages:", sorted(df.age.unique()))
    # Main table: total age, by geo x generation x origin
    main = df[df["age"] == "Total - Age"].copy()
    main["hyphenation"] = (main["multiple"] / main["total"]).round(4)
    main = main.sort_values(["origin", "geo", "generation"])
    main.to_csv("output/origin_by_generation.csv", index=False)
    # Age detail: within-generation age gradient (Canada only, all ages kept)
    age = df[(df["geo"] == "Canada") & (df["age"].isin(AGE_GROUPS))].copy()
    age["hyphenation"] = (age["multiple"] / age["total"]).round(4)
    age.to_csv("output/origin_by_generation_age.csv", index=False)
    print(main[main["origin"] == "Chinese"].to_string())
    print("\nCanada totals (all origins):")
    print(main[(main["geo"] == "Canada") & (main["origin"] == "Total - Ethnic or cultural origin")].to_string())


if __name__ == "__main__":
    main()
