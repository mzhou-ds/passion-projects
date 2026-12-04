#!/usr/bin/env python3
"""Analysis: how much do English translations of the Tao Te Ching and the
Analects disagree, chapter by chapter -- and does the mystical text diverge
more than the practical one?

Outputs data/processed/results.json and findings.txt (numbers for the README).
"""
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from textutil import cosine, tfidf_vectors, tokenize

from scipy import stats

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "data" / "processed"
random.seed(20261204)

chs = json.load(open(OUT / "chapters.json"))
report = json.load(open(OUT / "parse_report.json"))
merged_tao = {t: set(report["merged"]["tao"].get(t, [])) for t in ("carus", "medhurst")}


def wc(text):
    return len(re.findall(r"[A-Za-z']+", text))


def jaccard(a, b):
    sa, sb = set(a), set(b)
    return len(sa & sb) / len(sa | sb) if sa | sb else 0.0


def chapter_similarity(work, tr_a, tr_b, exclude=frozenset()):
    """Per-unit TF-IDF cosine + Jaccard between two translators of one work.
    Returns list of dicts {unit, sim, jac, words_a, words_b}."""
    A, B = chs[work][tr_a], chs[work][tr_b]
    keys = sorted(set(A) & set(B)) if work == "analects" else \
        sorted(set(A) & set(B), key=lambda k: int(k))
    keys = [k for k in keys if k not in exclude]
    docs_a = [tokenize(A[k]) for k in keys]
    docs_b = [tokenize(B[k]) for k in keys]
    vecs = tfidf_vectors(docs_a + docs_b)
    va, vb = vecs[:len(keys)], vecs[len(keys):]
    out = []
    for i, k in enumerate(keys):
        out.append({"unit": k,
                    "sim": cosine(va[i], vb[i]),
                    "jac": jaccard(docs_a[i], docs_b[i]),
                    "words_a": len(docs_a[i]), "words_b": len(docs_b[i])})
    return out


def null_baseline(work, tr, n_pairs=300):
    """Similarity between DIFFERENT chapters of the same translation: the
    chance level for this work's chapter length. Uses TF-IDF over that
    translator's chapters only."""
    A = chs[work][tr]
    keys = sorted(A, key=lambda k: (len(k), k))
    docs = [tokenize(A[k]) for k in keys]
    vecs = tfidf_vectors(docs)
    sims = []
    for _ in range(n_pairs):
        i, j = random.sample(range(len(keys)), 2)
        sims.append(cosine(vecs[i], vecs[j]))
    return sims


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def median(xs):
    s = sorted(xs)
    return s[len(s) // 2] if s else float("nan")


results = {}

# ------------------------------------------------------------------ headline
tao = chapter_similarity("tao", "legge", "carus",
                         exclude=merged_tao["carus"])
ana = chapter_similarity("analects", "legge", "ku")
tao_sims = [r["sim"] for r in tao]
ana_sims = [r["sim"] for r in ana]
tao_jac = [r["jac"] for r in tao]
ana_jac = [r["jac"] for r in ana]

u, p = stats.mannwhitneyu(tao_sims, ana_sims, alternative="two-sided")
uj, pj = stats.mannwhitneyu(tao_jac, ana_jac, alternative="two-sided")

# length control: restrict to units where both translations are 40-150 words
def length_band(rows, lo=40, hi=150):
    return [r for r in rows if lo <= r["words_a"] <= hi and lo <= r["words_b"] <= hi]

tao_band = length_band(tao)
ana_band = length_band(ana)
ub, pb = stats.mannwhitneyu([r["sim"] for r in tao_band],
                            [r["sim"] for r in ana_band], alternative="two-sided")

# regression adjustment: similarity ~ work + log(words)
import numpy as np
all_rows = ([(1, math.log(r["words_a"] + r["words_b"]), r["sim"]) for r in tao] +
            [(0, math.log(r["words_a"] + r["words_b"]), r["sim"]) for r in ana])
X = np.array([[1, w, l] for w, l, _ in all_rows])
y = np.array([s for _, _, s in all_rows])
beta, *_ = np.linalg.lstsq(X, y, rcond=None)
# standard error of the work coefficient
resid = y - X @ beta
dof = len(y) - 3
s2 = float(resid @ resid) / dof
cov = s2 * np.linalg.inv(X.T @ X)
se_work = math.sqrt(cov[1, 1])
t_work = beta[1] / se_work

# null baselines
tao_null = null_baseline("tao", "legge")
ana_null = null_baseline("analects", "legge")

results["headline"] = {
    "tao_n": len(tao), "analects_n": len(ana),
    "tao_mean_sim": mean(tao_sims), "analects_mean_sim": mean(ana_sims),
    "tao_median_sim": median(tao_sims), "analects_median_sim": median(ana_sims),
    "tao_mean_jac": mean(tao_jac), "analects_mean_jac": mean(ana_jac),
    "mannwhitney_u": float(u), "mannwhitney_p": float(p),
    "jaccard_u": float(uj), "jaccard_p": float(pj),
    "length_band": {"tao_n": len(tao_band), "analects_n": len(ana_band),
                    "tao_mean": mean([r["sim"] for r in tao_band]),
                    "analects_mean": mean([r["sim"] for r in ana_band]),
                    "u": float(ub), "p": float(pb)},
    "regression": {"work_coef": float(beta[1]), "se": float(se_work),
                   "t": float(t_work), "logwords_coef": float(beta[2])},
    "null_baseline": {"tao_mean": mean(tao_null), "analects_mean": mean(ana_null)},
    "tao_signal_above_null": mean(tao_sims) - mean(tao_null),
    "analects_signal_above_null": mean(ana_sims) - mean(ana_null),
}

# ------------------------------------------------- most/least contested Tao
tao_sorted = sorted(tao, key=lambda r: r["sim"])
carus_titles = {}
raw_carus = chs["tao"]["carus"]
for k, text in raw_carus.items():
    m = re.match(r"\s*\d+\.\s+([A-Z][A-Z'’ ,&\-]+)\.", text)
    carus_titles[k] = m.group(1).strip().title() if m else f"Chapter {k}"
results["tao_most_contested"] = [
    {"chapter": r["unit"], "title": carus_titles.get(r["unit"], ""),
     "sim": r["sim"], "words": r["words_a"]} for r in tao_sorted[:5]]
results["tao_least_contested"] = [
    {"chapter": r["unit"], "title": carus_titles.get(r["unit"], ""),
     "sim": r["sim"], "words": r["words_a"]} for r in tao_sorted[-5:]][::-1]
results["tao_all"] = tao
results["analects_all"] = ana

# ------------------------------------------------- verse vs prose mechanism
# Legge versified some Tao chapters as rhymed quatrains and left others as
# prose. Does the verse/prose split explain WHICH chapters diverge most?
# Verse-ness: share of non-empty lines shorter than 60 chars in Legge's text.
def verse_share(text):
    lines = [l for l in text.splitlines() if l.strip()]
    if not lines:
        return 0.0
    return sum(1 for l in lines if len(l.strip()) < 60) / len(lines)


leg_tao = chs["tao"]["legge"]
verse = {k: verse_share(v) for k, v in leg_tao.items()}
tao_by_sim = {r["unit"]: r["sim"] for r in tao}
verse_ch = [k for k, v in verse.items() if v >= 0.5 and k in tao_by_sim]
prose_ch = [k for k, v in verse.items() if v < 0.5 and k in tao_by_sim]
uv, pv = stats.mannwhitneyu([tao_by_sim[k] for k in verse_ch],
                            [tao_by_sim[k] for k in prose_ch],
                            alternative="two-sided")
results["verse_mechanism"] = {
    "verse_chapters": len(verse_ch), "prose_chapters": len(prose_ch),
    "verse_mean_sim": mean([tao_by_sim[k] for k in verse_ch]),
    "prose_mean_sim": mean([tao_by_sim[k] for k in prose_ch]),
    "u": float(uv), "p": float(pv),
    "verse_chapter_list": sorted(verse_ch, key=int),
}

# ------------------------------------------------------------ fingerprints
def log_odds_fingerprint(work, translators):
    """Smoothed log-odds of each word for each translator vs the others.
    OCR garbage is filtered out: a word must appear in the clean (Legge)
    vocabulary or at least 10 times in this translator's own text."""
    counts = {}
    totals = {}
    for tr in translators:
        c = Counter()
        for text in chs[work][tr].values():
            c.update(tokenize(text))
        counts[tr] = c
        totals[tr] = sum(c.values())
    clean_vocab = set(counts["legge"])
    vocab = set()
    for c in counts.values():
        vocab |= set(c)
    out = {}
    for tr in translators:
        others = Counter()
        for t2 in translators:
            if t2 != tr:
                others.update(counts[t2])
        n_other = sum(others.values())
        scores = {}
        for w in vocab:
            a, b = counts[tr][w], others[w]
            if a < 5 or (w not in clean_vocab and a < 10):
                continue
            lo = math.log((a + 0.5) / (totals[tr] + 0.5 * len(vocab))) - \
                math.log((b + 0.5) / (n_other + 0.5 * len(vocab)))
            scores[w] = lo
        out[tr] = sorted(scores.items(), key=lambda kv: -kv[1])[:12]
    return out


results["fingerprints_tao"] = log_odds_fingerprint(
    "tao", ["legge", "carus", "chalmers"])
results["fingerprints_analects"] = log_odds_fingerprint(
    "analects", ["legge", "ku"])

# -------------------------------------------------------------- renderings
def phrase_rate(text, pattern):
    words = wc(text)
    hits = len(re.findall(pattern, text, flags=re.I))
    return hits, hits / words * 10000 if words else 0


def whole_text(work, tr):
    return re.sub(r"\s+", " ", " ".join(chs[work][tr].values()))


tao_texts = {tr: whole_text("tao", tr) for tr in ("legge", "carus", "chalmers")}
ana_texts = {tr: whole_text("analects", tr) for tr in ("legge", "ku")}

tao_patterns = {
    "tao (the word itself)": r"\btao\b",
    "the Way": r"\bthe way\b",
    "Reason": r"\breason\b",
    "Nature": r"\bnature\b",
    "God": r"\bgod\b",
    "Virtue": r"\bvirtue\b",
    "Power": r"\bpower\b",
    "non-action / inaction": r"\bnon-?action\b|\binaction\b",
    "the sage": r"\bthe sage\b",
    "the holy man": r"\bholy man\b",
}
ana_patterns = {
    "superior man": r"\bsuperior man\b",
    "gentleman": r"\bgentleman\b",
    "princely man": r"\bprincely man\b",
    "noble man": r"\bnoble man\b",
    "benevolence": r"\bbenevolence\b",
    "goodness": r"\bgoodness\b",
    "love (the word)": r"\blove\b",
    "propriety": r"\bpropriety\b",
    "rites": r"\brites\b",
    "ceremony / ceremonies": r"\bceremon\w*\b",
    "the Master": r"\bthe master\b",
    "Confucius (by name)": r"\bconfucius\b",
}

results["renderings_tao"] = {
    name: {tr: [phrase_rate(t, pat)[0], round(phrase_rate(t, pat)[1], 1)]
           for tr, t in tao_texts.items()}
    for name, pat in tao_patterns.items()}
results["renderings_analects"] = {
    name: {tr: [phrase_rate(t, pat)[0], round(phrase_rate(t, pat)[1], 1)]
           for tr, t in ana_texts.items()}
    for name, pat in ana_patterns.items()}

# ------------------------------------------------- Soothill: how much is Legge?
# Measured at parse time, BEFORE stripping the quoted sentences (see
# parse_report.json). Key: L.=Legge, Z.=Zottoli, K.=Ku, C.=Chutzu commentary,
# Couv.=Couvreur (Soothill's Abbreviations, p.116).
q = report["soothill_quotes_raw"]
translator_quotes = sum(n for k, n in q["words"].items() if k in ("L", "Z", "K", "Couv."))
results["soothill_quotes"] = {
    "total_words": q["total_words"],
    "quoted_sentences": q["sentences"],
    "quoted_words": q["words"],
    "quoted_share_pct": q["quoted_share_pct"],
    "translator_quote_words": translator_quotes,
    "translator_quote_share_pct": round(100 * translator_quotes / q["total_words"], 1),
    "legge_quote_sentences": q["sentences"].get("L", 0),
    "legge_quote_words": q["words"].get("L", 0),
}

# ------------------------------------------------- Ku and the word for li
# In chapters where Legge says "propriety", does Ku use ANY standard
# rendering of li, or does he paraphrase it away?
li_words = {"propriety", "ceremony", "rites", "manners", "courtesy",
            "etiquette", "decorum", "usage", "ceremonies", "rite"}
leg_ch = chs["analects"]["legge"]
ku_ch = chs["analects"]["ku"]
prop_keys = [k for k in leg_ch if "propriety" in leg_ch[k].lower()]
ku_with_li = sum(1 for k in prop_keys
                 if k in ku_ch and li_words & set(tokenize(ku_ch[k])))
results["ku_li_diffusion"] = {
    "legge_propriety_chapters": len(prop_keys),
    "ku_chapters_with_any_li_word": ku_with_li,
    "ku_chapters_without_any_li_word": len(prop_keys) - ku_with_li,
}

# ------------------------------------------------------- Chapter 1 exhibit
def first_words(text, n=60):
    return " ".join(text.split()[:n])

results["chapter1_exhibit"] = {
    "legge": first_words(chs["tao"]["legge"]["1"], 55),
    "carus": first_words(chs["tao"]["carus"]["1"], 55),
    # Chalmers has no chapter split (headings too mangled); whole text starts at ch 1
    "chalmers": first_words(chs["tao"]["chalmers"]["whole"], 55),
    # Medhurst ch 1 is fused with ch 2 (heading lost); first 55 words are ch 1
    "medhurst": first_words(chs["tao"]["medhurst"]["1"], 55)}

# ------------------------------------------------- whole-text pairwise sims
def whole_text_sims(work, translators):
    docs = [tokenize(whole_text(work, tr)) for tr in translators]
    vecs = tfidf_vectors(docs)
    out = {}
    for i, a in enumerate(translators):
        for j, b in enumerate(translators):
            if j > i:
                out[f"{a}-{b}"] = round(cosine(vecs[i], vecs[j]), 3)
    return out


results["whole_text_sims_tao"] = whole_text_sims(
    "tao", ["legge", "carus", "chalmers", "medhurst"])
results["whole_text_sims_analects"] = whole_text_sims(
    "analects", ["legge", "ku", "soothill"])

json.dump(results, open(OUT / "results.json", "w"), indent=2)

# ------------------------------------------------------------ findings.txt
h = results["headline"]
lines = []
lines.append("HEADLINE TEST: per-chapter TF-IDF cosine similarity between translations")
lines.append(f"Tao (Legge vs Carus, n={h['tao_n']} chapters): mean sim {h['tao_mean_sim']:.3f}, median {h['tao_median_sim']:.3f}")
lines.append(f"Analects (Legge vs Ku, n={h['analects_n']} chapters): mean sim {h['analects_mean_sim']:.3f}, median {h['analects_median_sim']:.3f}")
lines.append(f"Mann-Whitney U p = {h['mannwhitney_p']:.2e}")
lines.append(f"Jaccard check: Tao {h['tao_mean_jac']:.3f} vs Analects {h['analects_mean_jac']:.3f}, p = {h['jaccard_p']:.2e}")
lines.append(f"Length band 40-150 words: Tao n={h['length_band']['tao_n']} mean {h['length_band']['tao_mean']:.3f}; "
             f"Analects n={h['length_band']['analects_n']} mean {h['length_band']['analects_mean']:.3f}; p = {h['length_band']['p']:.2e}")
lines.append(f"Regression (sim ~ work + log words): work coef {h['regression']['work_coef']:.3f} (SE {h['regression']['se']:.3f}, t={h['regression']['t']:.1f}); log-words coef {h['regression']['logwords_coef']:.3f}")
lines.append(f"Null baselines (different chapters, same translator): Tao {h['null_baseline']['tao_mean']:.3f}, Analects {h['null_baseline']['analects_mean']:.3f}")
lines.append(f"Signal above null: Tao {h['tao_signal_above_null']:.3f}, Analects {h['analects_signal_above_null']:.3f}")
lines.append("")
lines.append("MOST CONTESTED TAO CHAPTERS (lowest Legge-Carus similarity):")
for r in results["tao_most_contested"]:
    lines.append(f"  ch {r['chapter']} ({r['title']}): sim {r['sim']:.3f}, {r['words']} words")
lines.append("LEAST CONTESTED TAO CHAPTERS:")
for r in results["tao_least_contested"]:
    lines.append(f"  ch {r['chapter']} ({r['title']}): sim {r['sim']:.3f}, {r['words']} words")
lines.append("")
lines.append("SOOTHILL QUOTING: %.1f%% of his words are other people's renderings "
             "(L.=Legge, Z.=Zottoli, K.=Ku, Couv.=Couvreur, C.=Chutzu commentary); "
             "Legge quotes alone = %d sentences, %d words"
             % (results["soothill_quotes"]["quoted_share_pct"],
                results["soothill_quotes"]["legge_quote_sentences"],
                results["soothill_quotes"]["legge_quote_words"]))
lines.append("KU AND LI: of the %d chapters where Legge says 'propriety', Ku uses "
             "any standard li-word in only %d; in %d he paraphrases it away entirely"
             % (results["ku_li_diffusion"]["legge_propriety_chapters"],
                results["ku_li_diffusion"]["ku_chapters_with_any_li_word"],
                results["ku_li_diffusion"]["ku_chapters_without_any_li_word"]))
lines.append("WHOLE-TEXT SIMILARITY (Tao): " + str(results["whole_text_sims_tao"]))
lines.append("WHOLE-TEXT SIMILARITY (Analects): " + str(results["whole_text_sims_analects"]))
open(OUT.parent.parent / "findings.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
