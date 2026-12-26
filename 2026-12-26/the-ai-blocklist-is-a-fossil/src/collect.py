"""Census of AI-crawler rules in robots.txt (plus llms.txt on the top 1,000).

Sample: Majestic Million (downloads.majestic.com/majestic_million.csv),
fetched 2026-12-26. Two strata:
  - top1000: ranks 1-1,000, all of them
  - tail:    every 10th domain from ranks 1,001-11,000 (1,000 domains)

For each domain we GET https://<domain>/robots.txt (one retry, 6s timeout,
16 workers, identified user-agent). For top1000 we also GET /llms.txt.
Raw records land in data/census_raw.jsonl.gz. This measures what files
ask for, not what crawlers actually do, and not firewall/Cloudflare rules
that never appear in robots.txt.
"""
import csv
import gzip
import io
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

MAJESTIC = "https://downloads.majestic.com/majestic_million.csv"
UA = "Mozilla/5.0 (research; robots census; contact via github mzhou-ds)"


def sample():
    raw = requests.get(MAJESTIC, timeout=60, headers={"User-Agent": UA}).text
    rows = list(csv.DictReader(io.StringIO(raw)))
    out = [(int(r["GlobalRank"]), r["Domain"], "top1000") for r in rows[:1000]]
    out += [(int(r["GlobalRank"]), r["Domain"], "tail")
            for r in rows[1000:11000:10]]
    return out


def get(url):
    err = ""
    for _ in range(2):
        try:
            r = requests.get(url, timeout=6, headers={"User-Agent": UA})
            return r.status_code, r.text[:300000]
        except Exception as e:  # DNS, TLS, proxy, timeout: record and move on
            err = str(e)[:80]
            time.sleep(1)
    return 0, err


def job(item):
    rank, dom, stratum = item
    st, txt = get(f"https://{dom}/robots.txt")
    rec = {"rank": rank, "domain": dom, "stratum": stratum,
           "robots_status": st, "robots": txt if st == 200 else ""}
    if stratum == "top1000":
        st2, txt2 = get(f"https://{dom}/llms.txt")
        rec["llms_status"] = st2
        rec["llms_head"] = txt2[:2000] if st2 == 200 else ""
    return rec


if __name__ == "__main__":
    items = sample()
    print("sample", len(items))
    with gzip.open("data/census_raw.jsonl.gz", "wt") as out, \
            ThreadPoolExecutor(16) as ex:
        futs = [ex.submit(job, s) for s in items]
        for i, f in enumerate(as_completed(futs), 1):
            out.write(json.dumps(f.result()) + "\n")
            if i % 250 == 0:
                print(i, flush=True)
    print("done")
