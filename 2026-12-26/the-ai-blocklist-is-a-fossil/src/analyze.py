"""Parse the census and test three claims:

1. Purpose vs age: do sites block training bots and welcome search/user
   bots (deliberate unbundling), or do block rates just track how long a
   bot name has been circulating in copy-pasted blocklists (fossil)?
2. Retired names: are dead user-agent tokens (anthropic-ai, Claude-Web,
   retired July 2024) still blocked more than live successor bots?
3. Template maximalism: is blocking surgical (1-3 bots) or all-or-nothing?

Status per bot per site: full-block (Disallow: /), partial (some Disallow
paths), explicit-allow (named, no Disallow), absent (never named, so the
wildcard group applies). "Effective" full-block adds wildcard Disallow: /
for unnamed bots.
"""
import csv
import gzip
import json
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# token -> (operator, purpose, approx. year the token entered circulation)
BOTS = {
    "gptbot": ("OpenAI", "training", 2023.6),
    "oai-searchbot": ("OpenAI", "search", 2024.6),
    "chatgpt-user": ("OpenAI", "user-fetch", 2023.2),
    "claudebot": ("Anthropic", "training", 2023.9),
    "claude-searchbot": ("Anthropic", "search", 2026.1),
    "claude-user": ("Anthropic", "user-fetch", 2026.1),
    "perplexitybot": ("Perplexity", "search", 2024.0),
    "perplexity-user": ("Perplexity", "user-fetch", 2025.0),
    "ccbot": ("Common Crawl", "training", 2013.0),
    "bytespider": ("ByteDance", "training", 2023.5),
    "google-extended": ("Google", "training token", 2023.7),
    "applebot-extended": ("Apple", "training token", 2024.4),
    "meta-externalagent": ("Meta", "training", 2024.5),
    "meta-externalfetcher": ("Meta", "user-fetch", 2025.5),
    "amazonbot": ("Amazon", "training/search", 2024.3),
    "cohere-ai": ("Cohere", "training", 2024.2),
    "diffbot": ("Diffbot", "extraction", 2020.0),
    "ai2bot": ("AI2", "training", 2024.5),
    "youbot": ("You.com", "search", 2024.0),
    "timpibot": ("Timpi", "training", 2024.5),
    "omgili": ("Webz.io", "training", 2020.0),
    "anthropic-ai": ("Anthropic", "RETIRED 2024", 2023.0),
    "claude-web": ("Anthropic", "RETIRED 2024", 2023.0),
}
PURPOSE_COLOR = {"training": "#c0392b", "training token": "#e67e22",
                 "training/search": "#c0392b", "extraction": "#7f8c8d",
                 "search": "#2471a3", "user-fetch": "#1e8449",
                 "RETIRED 2024": "#000000"}


def groups(text):
    """robots.txt -> {user-agent token: [(rule, path), ...]} (RFC 9309-ish)."""
    out, cur, last_ua = {}, [], False
    for line in text.splitlines():
        line = line.split("#")[0].strip()
        if not line or ":" not in line:
            continue
        k, v = [x.strip() for x in line.split(":", 1)]
        k = k.lower()
        if k == "user-agent":
            if not last_ua:
                cur = []
            cur.append(v.lower())
            out.setdefault(v.lower(), [])
            last_ua = True
        elif k in ("disallow", "allow"):
            for ua in cur:
                out.setdefault(ua, []).append((k, v))
            last_ua = False
        else:
            last_ua = False
    return out


def status(g, bot):
    if bot not in g:
        return "absent"
    rules = g[bot]
    if any(k == "disallow" and v == "/" for k, v in rules):
        return "full-block"
    if any(k == "disallow" and v for k, v in rules):
        return "partial"
    return "explicit-allow"


def llms_real(r):
    h = (r.get("llms_head") or "").strip()
    return (r.get("llms_status") == 200 and h.startswith("#")
            and ("http" in h or "](" in h))


def main():
    recs = [json.loads(l) for l in gzip.open("data/census_raw.jsonl.gz", "rt")]
    for r in recs:
        r["_g"] = groups(r["robots"]) if r["robots_status"] == 200 else {}
    top = [r for r in recs if r["stratum"] == "top1000" and r["robots_status"] == 200]
    tail = [r for r in recs if r["stratum"] == "tail" and r["robots_status"] == 200]
    S = {"n_attempted": len(recs), "n_top_readable": len(top),
         "n_tail_readable": len(tail)}

    def rate(pool, bot, want="full-block"):
        return sum(status(r["_g"], bot) == want for r in pool) / len(pool)

    S["bots"] = {b: {"operator": op, "purpose": pu, "since": yr,
                     "top_full_block": round(rate(top, b), 4),
                     "tail_full_block": round(rate(tail, b), 4),
                     "top_absent": round(rate(top, b, "absent"), 4),
                     "top_explicit_allow": round(rate(top, b, "explicit-allow"), 4)}
                 for b, (op, pu, yr) in BOTS.items()}
    S["top_no_ai_mention"] = round(
        sum(not any(b in r["_g"] for b in BOTS) for r in top) / len(top), 4)
    S["top_any_ai_full_block"] = round(
        sum(any(status(r["_g"], b) == "full-block" for b in BOTS)
            for r in top) / len(top), 4)
    S["tail_any_ai_full_block"] = round(
        sum(any(status(r["_g"], b) == "full-block" for b in BOTS)
            for r in tail) / len(tail), 4)
    S["top_wildcard_full_block"] = round(rate(top, "*"), 4)
    S["top_usage_ai_training"] = sum("__usage" in r["robots"].lower() for r in top)
    S["top_llms_real"] = sum(llms_real(r) for r in top)

    # The unbundling test, per operator trio.
    S["trios"] = {}
    for name, trio in [("OpenAI", ["gptbot", "oai-searchbot", "chatgpt-user"]),
                       ("Anthropic", ["claudebot", "claude-searchbot", "claude-user"])]:
        blk = [r for r in top if status(r["_g"], trio[0]) == "full-block"]
        S["trios"][name] = {
            "training_blockers": len(blk),
            "search_also_full_blocked": sum(status(r["_g"], trio[1]) == "full-block" for r in blk),
            "search_never_named": sum(status(r["_g"], trio[1]) == "absent" for r in blk),
            "search_explicitly_allowed": sum(status(r["_g"], trio[1]) == "explicit-allow" for r in blk),
        }

    # Retired-name gap: block the dead token, not the live training bot.
    for label, pool in [("top", top), ("tail", tail)]:
        retired = [r for r in pool
                   if "full-block" in (status(r["_g"], "anthropic-ai"),
                                       status(r["_g"], "claude-web"))]
        gap = [r for r in retired if status(r["_g"], "claudebot") != "full-block"]
        S[f"{label}_retired_blockers"] = len(retired)
        S[f"{label}_retired_gap"] = len(gap)
        S[f"{label}_retired_gap_domains"] = [r["domain"] for r in gap]

    # Block-set size: surgical vs template.
    sizes = Counter(sum(status(r["_g"], b) == "full-block" for b in BOTS)
                    for r in top)
    S["top_block_set_sizes"] = {str(k): sizes.get(k, 0) for k in range(24)}

    # llms.txt cross-tab.
    withl = [r for r in top if llms_real(r)]
    without = [r for r in top if not llms_real(r)]
    S["llms"] = {
        "n": len(withl),
        "any_ai_block_with": round(sum(
            any(status(r["_g"], b) == "full-block" for b in BOTS)
            for r in withl) / max(len(withl), 1), 4),
        "any_ai_block_without": round(sum(
            any(status(r["_g"], b) == "full-block" for b in BOTS)
            for r in without) / len(without), 4),
        "gptbot_block_with": round(rate(withl, "gptbot"), 4) if withl else None,
        "gptbot_block_without": round(rate(without, "gptbot"), 4),
    }

    json.dump(S, open("data/summary.json", "w"), indent=1)

    # Per-domain derived table.
    with open("data/per_domain.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rank", "domain", "stratum", "robots_status",
                    "llms_real", "n_ai_full_blocked"] + list(BOTS))
        for r in sorted(recs, key=lambda x: x["rank"]):
            w.writerow([r["rank"], r["domain"], r["stratum"],
                        r["robots_status"],
                        int(llms_real(r)) if r["stratum"] == "top1000" else "",
                        sum(status(r["_g"], b) == "full-block" for b in BOTS)]
                       + [status(r["_g"], b) for b in BOTS])

    # ---- charts ----
    order = sorted(BOTS, key=lambda b: -S["bots"][b]["top_full_block"])
    fig, ax = plt.subplots(figsize=(10, 7))
    y = range(len(order))
    ax.barh([i + 0.2 for i in y], [S["bots"][b]["top_full_block"] * 100 for b in order],
            height=0.4, color=[PURPOSE_COLOR[BOTS[b][1]] for b in order],
            label="top 1,000")
    ax.barh([i - 0.2 for i in y], [S["bots"][b]["tail_full_block"] * 100 for b in order],
            height=0.4, color=[PURPOSE_COLOR[BOTS[b][1]] for b in order],
            alpha=0.35, label="ranks 1k-11k sample")
    ax.set_yticks(list(y))
    ax.set_yticklabels([f"{b} ({BOTS[b][1]})" for b in order], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("% of readable robots.txt with Disallow: / for this bot")
    ax.set_title("Dead bots outrank live ones: full-block rate by AI crawler")
    ax.legend()
    fig.tight_layout()
    fig.savefig("charts/block_rate_by_bot.png", dpi=150)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, (name, t) in zip(axes, S["trios"].items()):
        vals = [t["search_also_full_blocked"], t["search_never_named"],
                t["search_explicitly_allowed"]]
        rest = t["training_blockers"] - sum(vals)
        ax.bar(["search bot\nalso blocked", "search bot\nnever named",
                "search bot\nexplicitly allowed", "partial / other"],
               vals + [rest],
               color=["#c0392b", "#bdc3c7", "#1e8449", "#f39c12"])
        ax.set_title(f"{name}: of {t['training_blockers']} training-bot blockers")
        for i, v in enumerate(vals + [rest]):
            ax.text(i, v + 1, str(v), ha="center", fontsize=9)
    fig.suptitle("Unbundling by omission, not by decision")
    fig.tight_layout()
    fig.savefig("charts/unbundling_by_omission.png", dpi=150)

    fig, ax = plt.subplots(figsize=(10, 4))
    ks = list(range(24))
    ax.bar(ks, [S["top_block_set_sizes"][str(k)] for k in ks], color="#2471a3")
    ax.set_xlabel("number of the 23 tracked AI bots fully blocked (top 1,000)")
    ax.set_ylabel("sites")
    ax.set_title("Blocking is all-or-nothing: 0 bots, or a 13+ bot template")
    fig.tight_layout()
    fig.savefig("charts/block_set_size.png", dpi=150)

    print(json.dumps(S, indent=1)[:3000])


if __name__ == "__main__":
    main()
