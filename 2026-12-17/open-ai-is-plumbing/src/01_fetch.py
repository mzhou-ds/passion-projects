"""Fetch a download-weighted census of Hugging Face models.

Four pulls from the public HF API (no key needed):
  1. top 5,000 models by 30-day downloads (the demand census)
  2. top 1,000 models by likes (the hype census)
  3. 2,000 most recently created models (the supply sample)
  4. full catalogs for ~35 named orgs (labs, repackagers, communities)

Downloads on HF are a rolling 30-day count of file pulls. They measure
machine demand (CI jobs, app installs, pipelines re-fetching weights),
not unique humans. That distinction is part of the story, and it is
disclosed in the README rather than hidden.

Raw JSON is gzipped into data/raw/ so the analysis is reproducible
offline. Fresh requests.get per call (keep-alive hangs through some
proxies), with retries and backoff.
"""
import gzip
import json
import time
from pathlib import Path

import requests

BASE = "https://huggingface.co/api/models"
EXPAND = ["downloads", "likes", "gated", "lastModified", "createdAt",
          "pipeline_tag", "author", "tags", "library_name", "safetensors"]
RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

ORGS = [
    # flagship labs
    "meta-llama", "facebook", "Qwen", "Alibaba-NLP", "deepseek-ai", "BAAI",
    "google", "google-bert", "microsoft", "openai", "openai-community",
    "mistralai", "nvidia", "apple", "amazon", "ibm-granite", "allenai",
    "moonshotai", "zai-org", "MiniMaxAI", "stepfun-ai", "tencent",
    "stabilityai", "black-forest-labs", "HuggingFaceTB", "EleutherAI",
    # infrastructure / embedding shops
    "sentence-transformers", "cross-encoder", "intfloat", "autogluon",
    "argmaxinc",
    # repackagers and communities (the distribution layer)
    "unsloth", "Comfy-Org", "bartowski", "TheBloke", "mlx-community",
    "NousResearch",
]


def get(url, params=None):
    for attempt in range(5):
        try:
            r = requests.get(url, params=params, timeout=60)
            if r.status_code == 200:
                return r
            print(f"  HTTP {r.status_code} for {url} (attempt {attempt})")
        except requests.RequestException as e:
            print(f"  {e} (attempt {attempt})")
        time.sleep(2 ** attempt)
    raise RuntimeError(f"failed: {url}")


def paginate(params, want):
    """Follow Link-header cursors until we have `want` rows (or run out)."""
    rows, url, p = [], BASE, params
    while len(rows) < want:
        r = get(url, p)
        batch = r.json()
        if not batch:
            break
        rows.extend(batch)
        nxt = r.links.get("next", {}).get("url")
        if not nxt:
            break
        url, p = nxt, None  # cursor URL carries its own params
        time.sleep(0.2)
    return rows[:want]


def save(name, rows):
    path = RAW / f"{name}.json.gz"
    with gzip.open(path, "wt") as f:
        json.dump(rows, f)
    print(f"{name}: {len(rows)} rows -> {path.name}")


def main():
    expand = {"expand[]": EXPAND}
    save("top5000_downloads", paginate(
        {"sort": "downloads", "direction": -1, "limit": 1000, **expand}, 5000))
    save("top1000_likes", paginate(
        {"sort": "likes", "direction": -1, "limit": 1000, **expand}, 1000))
    save("recent2000", paginate(
        {"sort": "createdAt", "direction": -1, "limit": 1000, **expand}, 2000))
    orgs = {}
    for org in ORGS:
        rows = paginate({"author": org, "sort": "downloads", "direction": -1,
                         "limit": 1000, **expand}, 100000)
        orgs[org] = rows
        print(f"  org {org}: {len(rows)} models, "
              f"{sum(r['downloads'] for r in rows)/1e6:.1f}M downloads/mo")
    save("org_catalogs", orgs)


if __name__ == "__main__":
    main()
