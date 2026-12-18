"""Fetch matched lower-house debate days: Canada Hansard vs US Congressional Record.

Canada: House of Commons Hansard XML (ourcommons.ca), 44th Parliament 1st session,
every 5th sitting from No. 150 to No. 335 (spans roughly Feb 2023 - Dec 2024).
US: Congressional Record daily package zips (govinfo.gov), one House sitting day
per month, Jan 2023 - Dec 2024 (first Wed/Thu/Tue of the second week that exists).
Only the House section (PgH granules) is kept; Senate, Extensions of Remarks and
the Daily Digest are dropped so both corpora are lower-house floor speech.

Extracted plain text is gzipped into data/raw_text/. Re-running skips cached days.
"""
import gzip, io, re, time, zipfile, datetime, html
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import xml.etree.ElementTree as ET
import requests

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw_text"
RAW.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "musing-with-mike research (github.com/mzhou-ds/passion-projects)"}


def save(name, text):
    with gzip.open(RAW / f"{name}.txt.gz", "wt", encoding="utf-8") as f:
        f.write(text)


def fetch_canada(n):
    name = f"ca_han{n:03d}"
    if (RAW / f"{name}.txt.gz").exists():
        return name, "cached"
    url = f"https://www.ourcommons.ca/Content/House/441/Debates/{n:03d}/HAN{n:03d}-E.XML"
    r = requests.get(url, headers=UA, timeout=60)
    if r.status_code != 200:
        return name, f"HTTP {r.status_code}"
    root = ET.fromstring(r.content)
    date = ""
    for e in root.iter("ExtractedItem"):
        if e.get("Name") == "Date":
            date = (e.text or "").strip()
    # Walk in document order; tag each intervention with its Order of Business
    # (e.g. "Oral Questions") so Question Period can be split out later.
    lines = [f"#DATE {date}", f"#SOURCE {url}"]
    section = "unknown"
    for e in root.iter():
        if e.tag == "OrderOfBusinessTitle":
            section = " ".join("".join(e.itertext()).split())
        elif e.tag == "Intervention":
            speaker = ""
            paras = []
            for c in e:
                if c.tag == "PersonSpeaking":
                    speaker = " ".join("".join(c.itertext()).split())
                elif c.tag == "Content":
                    for p in c.iter("ParaText"):
                        paras.append(" ".join("".join(p.itertext()).split()))
            text = " ".join(paras).strip()
            if text:
                lines.append(f"[{section}] {speaker} :: {text}")
    save(name, "\n".join(lines))
    return name, date


def us_candidates():
    """One candidate sitting day per month: Wed, then Thu, then Tue of week 2."""
    out = []
    for year in (2023, 2024):
        for month in range(1, 13):
            days = [datetime.date(year, month, d) for d in range(8, 15)]
            wed = [d for d in days if d.weekday() == 2][0]
            out.append([wed, wed + datetime.timedelta(1), wed - datetime.timedelta(1)])
    return out


def fetch_us(cands):
    for d in cands:
        name = f"us_crec_{d.isoformat()}"
        if (RAW / f"{name}.txt.gz").exists():
            return name, "cached"
        url = f"https://www.govinfo.gov/content/pkg/CREC-{d.isoformat()}/zip/CREC-{d.isoformat()}.zip"
        r = None
        for attempt in range(4):
            try:
                r = requests.get(url, headers=UA, timeout=180)
                break
            except requests.RequestException:
                time.sleep(5 * (attempt + 1))
        if r is None or r.status_code != 200 or len(r.content) < 100_000:
            continue
        z = zipfile.ZipFile(io.BytesIO(r.content))
        parts = []
        for info in sorted(z.infolist(), key=lambda i: i.filename):
            fn = info.filename
            if "/html/" in fn and re.search(r"-PgH\d+(-\d+)?\.htm$", fn):
                raw = z.read(fn).decode("utf-8", "ignore")
                raw = re.sub(r"<[^>]+>", " ", raw)
                parts.append(html.unescape(raw))
        text = "\n".join(parts)
        text = re.sub(r"[ \t]+", " ", text)
        if len(text.split()) < 5000:  # pro-forma day, try next candidate
            continue
        save(name, f"#DATE {d.isoformat()}\n#SOURCE {url}\n" + text)
        return name, f"{len(text.split())} words"
    return str(cands[0]), "no sitting day found"


if __name__ == "__main__":
    ca = list(range(150, 336, 5))
    with ThreadPoolExecutor(max_workers=4) as ex:
        for name, status in ex.map(fetch_canada, ca):
            print(name, status, flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        for name, status in ex.map(fetch_us, us_candidates()):
            print(name, status, flush=True)
