"""Stream the Open Food Facts bulk TSV export and keep only the six target
countries and the columns this build needs. The full export is ~1.6 GB gz;
we never store it, we filter on the fly."""
import gzip, io, csv, sys
import requests

URL = "https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz"
TARGETS = [b"en:united-states", b"en:canada", b"en:united-kingdom",
           b"en:france", b"en:germany", b"en:australia"]
KEEP = ["code","product_name","brands","brands_tags","categories_tags",
        "countries_tags","labels_tags","nutriscore_grade","nova_group",
        "additives_n","ingredients_text","completeness","last_modified_t",
        "energy-kcal_100g","fat_100g","saturated-fat_100g","carbohydrates_100g",
        "sugars_100g","added-sugars_100g","fiber_100g","proteins_100g",
        "salt_100g","sodium_100g","caffeine_100g"]

def main(out="data/off_six_countries.csv.gz"):
    r = requests.get(URL, headers={"User-Agent": "MusingWithMike-build/1.0"},
                     stream=True, timeout=120)
    r.raise_for_status()
    gz = gzip.GzipFile(fileobj=r.raw)
    header = gz.readline().decode("utf-8", "replace").rstrip("\n").split("\t")
    idx = [header.index(c) for c in KEEP]
    ci = header.index("countries_tags")
    n_in = n_out = n_bad = 0
    with gzip.open(out, "wt", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(KEEP)
        for line in gz:
            n_in += 1
            if not any(t in line for t in TARGETS):
                continue
            parts = line.decode("utf-8", "replace").rstrip("\n").split("\t")
            if len(parts) != len(header):
                n_bad += 1
                continue
            if not any(t.decode() in parts[ci].split(",") for t in TARGETS):
                continue
            w.writerow([parts[i] for i in idx])
            n_out += 1
            if n_out % 100000 == 0:
                print(f"scanned {n_in:,} kept {n_out:,}", flush=True)
    print(f"done scanned={n_in:,} kept={n_out:,} malformed_skipped={n_bad:,}")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/off_six_countries.csv.gz")
