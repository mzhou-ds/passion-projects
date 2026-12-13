"""Fetch the philosopher funnel raw data.

Three public sources, no keys:
1. Gutendex (gutendex.com) - Project Gutenberg catalogue. `download_count`
   is downloads in the last 30 days, as reported by Gutenberg.
2. Wikimedia pageviews API - monthly English Wikipedia views per article,
   Jan 2016 - Nov 2025.
3. Open Library search API - ratings / want-to-read counts for each
   philosopher's flagship work (the "shelving" stage of the funnel).

Everything is cached to ../data/raw_*.json so reruns are offline.
"""
import json
import re
import time
from pathlib import Path

import requests

DATA = Path(__file__).resolve().parent.parent / "data"
DATA.mkdir(exist_ok=True)
UA = {"User-Agent": "musing-with-mike research (github.com/mzhou-ds/passion-projects)"}

# name, tradition, wikipedia article, gutendex author search terms (any match
# on author name), flagship work (title, wikipedia article or None)
ROSTER = [
    ("Marcus Aurelius", "Stoic", "Marcus_Aurelius", ["Marcus Aurelius"], ("Meditations", "Meditations")),
    ("Epictetus", "Stoic", "Epictetus", ["Epictetus"], ("Enchiridion", "Enchiridion_of_Epictetus")),
    ("Seneca", "Stoic", "Seneca_the_Younger", ["Seneca"], ("Letters from a Stoic", "Letters_to_Lucilius")),
    ("Laozi", "Taoist", "Laozi", ["Laozi", "Lao Tzu", "Lao-Tzu", "Laotzu"], ("Tao Te Ching", "Tao_Te_Ching")),
    ("Zhuangzi", "Taoist", "Zhuang_Zhou", ["Zhuangzi", "Chuang Tzu", "Chuang-Tzu"], ("Zhuangzi", "Zhuangzi_(book)")),
    ("Confucius", "Confucian", "Confucius", ["Confucius"], ("Analects", "Analects")),
    ("Mencius", "Confucian", "Mencius", ["Mencius"], ("Mencius", "Mencius_(book)")),
    ("Buddha (Dhammapada)", "Buddhist", "The_Buddha", ["Dhammapada"], ("The Dhammapada", "Dhammapada")),
    ("Ralph Waldo Emerson", "Transcendentalist", "Ralph_Waldo_Emerson", ["Emerson, Ralph Waldo"], ("Essays", "Essays:_First_Series")),
    ("Henry David Thoreau", "Transcendentalist", "Henry_David_Thoreau", ["Thoreau, Henry David"], ("Walden", "Walden")),
    ("Plato", "Greek", "Plato", ["Plato"], ("The Republic", "Republic_(Plato)")),
    ("Aristotle", "Greek", "Aristotle", ["Aristotle"], ("Nicomachean Ethics", "Nicomachean_Ethics")),
    ("Socrates", "Greek", "Socrates", ["Socrates"], (None, None)),  # wrote nothing: control case
    ("René Descartes", "Enlightenment", "René_Descartes", ["Descartes, René"], ("Meditations on First Philosophy", "Meditations_on_First_Philosophy")),
    ("Baruch Spinoza", "Enlightenment", "Baruch_Spinoza", ["Spinoza, Benedictus de", "Spinoza, Baruch"], ("Ethics", "Ethics_(Spinoza)")),
    ("David Hume", "Enlightenment", "David_Hume", ["Hume, David"], ("A Treatise of Human Nature", "A_Treatise_of_Human_Nature")),
    ("John Locke", "Enlightenment", "John_Locke", ["Locke, John"], ("An Essay Concerning Human Understanding", "An_Essay_Concerning_Human_Understanding")),
    ("Jean-Jacques Rousseau", "Enlightenment", "Jean-Jacques_Rousseau", ["Rousseau, Jean-Jacques"], ("The Social Contract", "The_Social_Contract")),
    ("Voltaire", "Enlightenment", "Voltaire", ["Voltaire"], ("Candide", "Candide")),
    ("Immanuel Kant", "Enlightenment", "Immanuel_Kant", ["Kant, Immanuel"], ("Critique of Pure Reason", "Critique_of_Pure_Reason")),
    ("John Stuart Mill", "Modern", "John_Stuart_Mill", ["Mill, John Stuart"], ("On Liberty", "On_Liberty")),
    ("Arthur Schopenhauer", "Modern", "Arthur_Schopenhauer", ["Schopenhauer, Arthur"], ("The World as Will and Representation", "The_World_as_Will_and_Representation")),
    ("Søren Kierkegaard", "Modern", "Søren_Kierkegaard", ["Kierkegaard, Søren"], ("Fear and Trembling", "Fear_and_Trembling")),
    ("Friedrich Nietzsche", "Modern", "Friedrich_Nietzsche", ["Nietzsche, Friedrich"], ("Thus Spoke Zarathustra", "Thus_Spoke_Zarathustra")),
    ("William James", "Modern", "William_James", ["James, William"], ("The Varieties of Religious Experience", "The_Varieties_of_Religious_Experience")),
    ("Karl Marx", "Modern", "Karl_Marx", ["Marx, Karl"], ("The Communist Manifesto", "The_Communist_Manifesto")),
    ("Sun Tzu", "Strategist", "Sun_Tzu", ["Sunzi", "Sun Tzu"], ("The Art of War", "The_Art_of_War")),
    ("Niccolò Machiavelli", "Strategist", "Niccolò_Machiavelli", ["Machiavelli, Niccolò"], ("The Prince", "The_Prince")),
]


def get_json(url, params=None, tries=4):
    for i in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=30)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return r.json()
        except Exception as e:
            print(f"  retry {i+1} {url[:80]}: {e}")
            time.sleep(min(60, 5 * 2 ** i))
    raise RuntimeError(f"failed: {url}")


def fetch_gutendex():
    out_path = DATA / "raw_gutendex.json"
    cache_dir = DATA / "gutendex_cache"
    cache_dir.mkdir(exist_ok=True)
    out = {}
    for name, trad, wiki, terms, flagship in ROSTER:
        cache = cache_dir / (re.sub(r"[^A-Za-z0-9]+", "_", name) + ".json")
        if cache.exists():
            out[name] = json.loads(cache.read_text())
            print(f"{name}: cached, {len(out[name])} editions")
            continue
        books = {}
        failed_terms = []
        for term in terms[:1]:
            url = "https://gutendex.com/books/"
            params = {"search": term, "languages": "en"}
            while url:
                try:
                    page = get_json(url, params, tries=5)
                except RuntimeError:
                    print(f"  !! giving up on term {term!r} for {name}")
                    failed_terms.append(term)
                    break
                params = None
                for b in page["results"]:
                    authors = [a["name"] for a in b["authors"]]
                    # keep only books actually BY this philosopher (or, for the
                    # Dhammapada, editions of the work itself)
                    if name.startswith("Buddha"):
                        keep = "dhammapada" in b["title"].lower()
                    else:
                        keep = any(t.split(",")[0].lower() in a.lower() for t in terms for a in authors)
                    if keep and "en" in b["languages"]:
                        books[b["id"]] = {
                            "id": b["id"], "title": b["title"],
                            "authors": authors,
                            "translators": [t["name"] for t in b["translators"]],
                            "download_count": b["download_count"],
                            "subjects": b["subjects"],
                        }
                url = page["next"]
                time.sleep(0.5)
        out[name] = sorted(books.values(), key=lambda b: -b["download_count"])
        total = sum(b["download_count"] for b in out[name])
        print(f"{name}: {len(out[name])} editions, {total} downloads/30d"
              + (f" (FAILED terms: {failed_terms})" if failed_terms else ""), flush=True)
        if not failed_terms:
            cache.write_text(json.dumps(out[name], indent=1, ensure_ascii=False))
    out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def fetch_pageviews():
    out_path = DATA / "raw_pageviews.json"
    if out_path.exists():
        return json.loads(out_path.read_text())
    out = {}
    articles = {"Gautama_Buddha", "Laozi"}  # pre-rename series, for splicing/audit
    for name, trad, wiki, terms, (ftitle, fwiki) in ROSTER:
        articles.add(wiki)
        if fwiki:
            articles.add(fwiki)
    for art in sorted(articles):
        url = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
               f"en.wikipedia/all-access/user/{art}/monthly/2016010100/2025113000")
        d = get_json(url)
        out[art] = {it["timestamp"][:6]: it["views"] for it in d["items"]} if d else {}
        print(f"{art}: {len(out[art])} months")
        time.sleep(0.3)
    out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def fetch_openlibrary():
    out_path = DATA / "raw_openlibrary.json"
    if out_path.exists():
        return json.loads(out_path.read_text())
    out = {}
    for name, trad, wiki, terms, (ftitle, fwiki) in ROSTER:
        if not ftitle:
            continue
        author_q = name.split(" (")[0]
        d = get_json("https://openlibrary.org/search.json",
                     {"title": ftitle, "author": author_q, "limit": 5,
                      "fields": "title,author_name,ratings_count,ratings_average,want_to_read_count,already_read_count,currently_reading_count,edition_count"})
        docs = (d or {}).get("docs", [])
        # pick the doc with the most ratings among plausible title matches
        docs = [x for x in docs if ftitle.split(" (")[0].lower()[:12] in x.get("title", "").lower()] or docs
        best = max(docs, key=lambda x: x.get("ratings_count", 0), default=None)
        out[name] = best
        print(f"{name} / {ftitle}: {best}")
        time.sleep(0.5)
    out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    fetch_pageviews()
    fetch_openlibrary()
    fetch_gutendex()
    print("done")


# --- Catalog-based download fetch (replaces search; Gutendex search is slow) ---
# Author patterns matched against the official Gutenberg catalog CSV
# (data/pg_catalog.csv.gz, from gutenberg.org/cache/epub/feeds/).
# English editions only ("en" among the language codes). Mencius has no
# English Gutenberg edition; Socrates wrote nothing. Both stay at zero.
CATALOG_PATTERNS = {
    "Marcus Aurelius": r"Marcus Aurelius",
    "Epictetus": r"^Epictetus",
    "Seneca": r"^Seneca, Lucius Annaeus",
    "Laozi": r"^Laozi",
    "Zhuangzi": r"^Zhuangzi",
    "Confucius": r"^Confucius",
    "Mencius": r"^Mencius|^Mengzi",
    "Ralph Waldo Emerson": r"^Emerson, Ralph Waldo",
    "Henry David Thoreau": r"^Thoreau, Henry David",
    "Plato": r"^Plato",
    "Aristotle": r"^Aristotle",
    "Socrates": r"^Socrates",
    "René Descartes": r"^Descartes, René",
    "Baruch Spinoza": r"^Spinoza, Benedictus de",
    "David Hume": r"^Hume, David",
    "John Locke": r"^Locke, John",
    "Jean-Jacques Rousseau": r"^Rousseau, Jean-Jacques",
    "Voltaire": r"^Voltaire",
    "Immanuel Kant": r"^Kant, Immanuel",
    "John Stuart Mill": r"^Mill, John Stuart",
    "Arthur Schopenhauer": r"^Schopenhauer, Arthur",
    "Søren Kierkegaard": r"^Kierkegaard, Søren",
    "Friedrich Nietzsche": r"^Nietzsche, Friedrich",
    "William James": r"^James, William, 1842",
    "Karl Marx": r"^Marx, Karl",
    "Sun Tzu": r"^Sunzi",
    "Niccolò Machiavelli": r"^Machiavelli, Niccolò",
}


def catalog_ids():
    """Map philosopher -> [gutenberg ids] from the official catalog CSV."""
    import csv
    import gzip
    rows = list(csv.DictReader(gzip.open(DATA / "pg_catalog.csv.gz", "rt",
                                          encoding="utf-8", errors="replace")))
    out = {}
    for name, pat in CATALOG_PATTERNS.items():
        out[name] = [int(r["Text#"]) for r in rows
                     if r["Type"] == "Text" and "en" in r["Language"].split("; ")
                     and re.search(pat, r["Authors"])]
    # Dhammapada: title match (no single author)
    out["Buddha (Dhammapada)"] = [int(r["Text#"]) for r in rows
                                  if r["Type"] == "Text" and "en" in r["Language"].split("; ")
                                  and "dhammapada" in r["Title"].lower()]
    return out


def fetch_downloads_by_id():
    """Batched Gutendex ids lookup: ~9 requests for the whole roster."""
    out_path = DATA / "raw_downloads.json"
    if out_path.exists():
        return json.loads(out_path.read_text())
    ids_by_name = catalog_ids()
    all_ids = sorted({i for v in ids_by_name.values() for i in v})
    print(f"{len(all_ids)} editions across {len(ids_by_name)} philosophers")
    books = {}
    for i in range(0, len(all_ids), 8):
        batch = all_ids[i:i + 8]
        d = get_json("https://gutendex.com/books/",
                     {"ids": ",".join(map(str, batch))}, tries=5)
        for b in d["results"]:
            books[b["id"]] = {
                "id": b["id"], "title": b["title"],
                "authors": [a["name"] for a in b["authors"]],
                "translators": [t["name"] for t in b["translators"]],
                "download_count": b["download_count"],
            }
        print(f"batch {i//8+1}: {len(books)} books so far", flush=True)
        time.sleep(3)
    out = {name: sorted([books[i] for i in ids if i in books],
                        key=lambda b: -b["download_count"])
           for name, ids in ids_by_name.items()}
    out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def fetch_ia_downloads():
    """Internet Archive lifetime downloads for Gutenberg-collection items,
    matched to catalog editions by Gutenberg id embedded in IA metadata
    where possible, else by normalized title. Fallback commitment metric
    while Gutendex is unreachable; validated against cached Gutendex totals.
    """
    out_path = DATA / "raw_ia.json"
    if out_path.exists():
        return json.loads(out_path.read_text())
    queries = {
        "Marcus Aurelius": '"Marcus Aurelius"', "Epictetus": '"Epictetus"',
        "Seneca": '"Seneca, Lucius Annaeus"', "Laozi": '"Laozi"',
        "Zhuangzi": '"Zhuangzi"', "Confucius": '"Confucius"',
        "Mencius": '"Mencius"', "Ralph Waldo Emerson": '"Emerson, Ralph Waldo"',
        "Henry David Thoreau": '"Thoreau, Henry David"', "Plato": '"Plato"',
        "Aristotle": '"Aristotle"', "René Descartes": '"Descartes, René"',
        "Baruch Spinoza": '"Spinoza, Benedictus de"', "David Hume": '"Hume, David"',
        "John Locke": '"Locke, John"', "Jean-Jacques Rousseau": '"Rousseau, Jean-Jacques"',
        "Voltaire": '"Voltaire"', "Immanuel Kant": '"Kant, Immanuel"',
        "John Stuart Mill": '"Mill, John Stuart"',
        "Arthur Schopenhauer": '"Schopenhauer, Arthur"',
        "Søren Kierkegaard": '"Kierkegaard, Søren"',
        "Friedrich Nietzsche": '"Nietzsche, Friedrich"',
        "William James": '"James, William"', "Karl Marx": '"Marx, Karl"',
        "Sun Tzu": '"Sunzi"', "Niccolò Machiavelli": '"Machiavelli, Niccolò"',
        "Buddha (Dhammapada)": '"Dhammapada"',
    }
    out = {}
    for name, q in queries.items():
        d = get_json("https://archive.org/advancedsearch.php", {
            "q": f"creator:({q}) AND collection:gutenberg AND language:eng",
            "fl[]": ["identifier", "title", "downloads", "creator"],
            "rows": 200, "output": "json"})
        docs = d["response"]["docs"] if d else []
        out[name] = docs
        print(f"{name}: {len(docs)} IA items, "
              f"{sum(x.get('downloads', 0) for x in docs)} lifetime downloads",
              flush=True)
        time.sleep(1)
    out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def fetch_downloads_rdf():
    """Exact 30-day download counts from Gutenberg's official RDF feed
    (cache/epub/feeds/rdf-files.tar.bz2). Each book's RDF carries
    <pgterms:downloads>, the same figure Gutendex republishes.
    Gutendex tarpitted this IP after sustained polling, so the sanctioned
    bulk feed is the primary source; cached Gutendex totals validate it.
    """
    import tarfile
    out_path = DATA / "raw_downloads.json"
    if out_path.exists():
        return json.loads(out_path.read_text())
    ids_by_name = catalog_ids()
    wanted = {i for v in ids_by_name.values() for i in v}
    books = {}
    with tarfile.open(DATA / "rdf-files.tar.bz2", "r:bz2") as tf:
        for member in tf:
            m = re.search(r"/pg(\d+)\.rdf$", member.name)
            if not m or int(m.group(1)) not in wanted:
                continue
            bid = int(m.group(1))
            xml = tf.extractfile(member).read().decode("utf-8", "replace")
            dl = re.search(r"<pgterms:downloads[^>]*>(\d+)</pgterms:downloads>", xml)
            title = re.search(r"<dcterms:title>(.*?)</dcterms:title>", xml, re.S)
            books[bid] = {
                "id": bid,
                "title": re.sub(r"\s+", " ", title.group(1)).strip() if title else "",
                "download_count": int(dl.group(1)) if dl else 0,
            }
            if len(books) == len(wanted):
                break
    print(f"matched {len(books)}/{len(wanted)} editions in RDF feed")
    out = {name: sorted([books[i] for i in ids if i in books],
                        key=lambda b: -b["download_count"])
           for name, ids in ids_by_name.items()}
    out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out
