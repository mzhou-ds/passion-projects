#!/usr/bin/env python3
"""Parse the seven translations into aligned chapters/books.

Outputs data/processed/chapters.json:
  {work: {translator: {unit_key: {"text": ..., "words": n, "merged": bool}}}}
and data/processed/parse_report.json with counts and validation diagnostics.

Works and units
---------------
* tao: 81 chapters, keyed "1".."81". Translators: legge (Wikisource, clean),
  carus (OCR, 6 headings mangled -> fused chapters flagged), medhurst (OCR,
  3 headings missing -> fused chapters flagged), chalmers (whole-text only,
  chapter headings too mangled to align; kept for whole-text metrics).
* analects: chapters, keyed "BOOK:CHAPTER" e.g. "I:1". Translators: legge
  (Wikisource, clean), ku (OCR, 18 segments mapped to books by TF-IDF, then
  DP-aligned chapter-by-chapter to Legge within each book), soothill (OCR;
  books split on BOOK markers, chapters on CHAPTER markers; sentences that
  quote other translators are stripped where identifiable).

Merged / fused chapters are excluded from per-unit comparisons downstream.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from textutil import (clean_ocr, cosine, from_roman, levenshtein, strip_wikitext,
                      tfidf_vectors, to_roman, tokenize)

HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "data" / "raw"
OUT = HERE.parent / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

ROMAN20 = [to_roman(i) for i in range(1, 21)]
report = {"warnings": []}


def warn(msg):
    report["warnings"].append(msg)
    print("WARN:", msg)


# ---------------------------------------------------------------- Tao: Legge
def parse_tao_legge():
    raw = (RAW / "tao_legge_wikisource.txt").read_text(encoding="utf-8")
    parts = re.split(r"(?m)^===(\d+)===\s*$", raw)
    # parts[0] is header junk; then (num, body) pairs
    chapters = {}
    for i in range(1, len(parts), 2):
        num = int(parts[i])
        body = strip_wikitext(parts[i + 1])
        chapters[str(num)] = body.strip()
    assert len(chapters) == 81, f"legge tao chapters: {len(chapters)}"
    return chapters


# ---------------------------------------------------------------- Tao: Carus
def parse_tao_carus():
    lines = (RAW / "canonofreasonvir00laoz.txt").read_text(
        encoding="utf-8", errors="replace").splitlines()
    # translation body: chapter 1 heading at ~line 7038; comments start ~9152
    start = next(i for i, l in enumerate(lines) if re.match(r"\s*1\.\s+REASON", l))
    end = next(i for i, l in enumerate(lines)
               if i > start and "COMMENTS" in l and "ALTERNATIVE" in l)
    body = lines[start:end]
    # split on all-caps chapter headings "N. TITLE."
    heads = []  # (line_idx, number)
    for i, l in enumerate(body):
        m = re.match(r"^\s*(\d+)\.\s+[A-Z][A-Z'’ ,&\-]{2,}\.?\s*$", l.strip())
        if m:
            heads.append((i, int(m.group(1))))
    # headings mark segment starts; a jump (b - a > 1) means the segment
    # starting at a contains chapters a..b-1 fused together.
    chapters, merged = {}, set()
    for k, (idx, num) in enumerate(heads):
        nxt = heads[k + 1][0] if k + 1 < len(heads) else len(body)
        nxt_num = heads[k + 1][1] if k + 1 < len(heads) else 82
        span = nxt_num - num
        text = "\n".join(body[idx:nxt])
        text = clean_ocr(text)
        # running headers survive on their own lines (page numbers vary)
        text = re.sub(r"(?im)^\s*\d*\s*Canon\s+of\s+Reason\s+and\s+Virtue\s*\d*\s*$",
                      " ", text)
        if span > 1:
            for c in range(num, nxt_num):
                merged.add(str(c))
            chapters[str(num)] = text.strip()  # stored under first number, flagged
        else:
            chapters[str(num)] = text.strip()
    if merged:
        warn(f"carus fused chapters (excluded from per-chapter comparisons): "
             f"{sorted(merged, key=int)}")
    return chapters, merged


# ------------------------------------------------------------- Tao: Medhurst
def _expand_medhurst_token(tok):
    """Expand systematic OCR confusions in a roman numeral token.
    Case matters: lowercase n/m/i/l are mangled II/III/I/I; uppercase T/H/J/U
    are mangled L/I/I/L-or-I depending on position."""
    chars = list(tok)
    out = []
    for pos, ch in enumerate(chars):
        if ch == "n":
            out.append("II")
        elif ch == "m":
            out.append("III")
        elif ch in "il":
            out.append("I")
        elif ch == "T":
            out.append("L")
        elif ch in "HJ":
            out.append("I")
        elif ch == "U":
            prev = chars[pos - 1] if pos > 0 else ""
            out.append("L" if prev in ("", "X") else "I")
        elif ch == "M" and pos == 0:
            out.append("L")  # leading M is a mangled L (e.g. MV = LIV)
        elif ch == "L" and pos == len(chars) - 1 and pos > 0 and chars[pos - 1] != "X":
            out.append("I")  # trailing L after a units digit is a mangled I
        else:
            out.append(ch)
    return "".join(out)


def parse_tao_medhurst():
    lines = (RAW / "medhurst.txt").read_text(
        encoding="utf-8", errors="replace").splitlines()
    heads = []
    for i, l in enumerate(lines):
        m = re.match(r"^\s*CHAPTER\s+([A-Za-z]+)", l.strip())
        if m:
            heads.append((i, m.group(1)))
    # DP assignment: headings in order -> strictly increasing numerals 1..81,
    # maximizing -levenshtein(expanded token, roman numeral), with a penalty
    # of 0.5 per skipped numeral (a skipped numeral = a fused chapter).
    expanded = [_expand_medhurst_token(tok) for _, tok in heads]
    K, N = len(heads), 81
    NEG = -1e9
    # dp[k][n] = best score assigning first k headings with k-th -> numeral n
    dp = [[NEG] * (N + 1) for _ in range(K + 1)]
    bt = [[None] * (N + 1) for _ in range(K + 1)]
    for n in range(1, N + 1):
        dp[1][n] = -levenshtein(expanded[0], to_roman(n)) - 0.5 * (n - 1)
        bt[1][n] = 0
    for k in range(2, K + 1):
        for n in range(k, N + 1):
            for p in range(k - 1, n):
                if dp[k - 1][p] == NEG:
                    continue
                s = dp[k - 1][p] - levenshtein(expanded[k - 1], to_roman(n)) \
                    - 0.5 * (n - p - 1)
                if s > dp[k][n]:
                    dp[k][n] = s
                    bt[k][n] = p
    # best final numeral: prefer ending at 81
    n_best = max(range(K, N + 1), key=lambda n: dp[K][n] + (0 if n == 81 else -2))
    nums = [0] * K
    n = n_best
    for k in range(K, 0, -1):
        nums[k - 1] = n
        n = bt[k][n]
    if nums[-1] != 81:
        warn(f"medhurst: last decoded numeral is {nums[-1]}, not 81")
    if any(b - a <= 0 for a, b in zip(nums, nums[1:])):
        warn("medhurst: decoded numerals not strictly increasing")
    chapters, merged = {}, set()
    for k, (idx, _) in enumerate(heads):
        num = nums[k]
        nxt = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        nxt_num = nums[k + 1] if k + 1 < len(heads) else 82
        span = nxt_num - num
        text = clean_ocr("\n".join(lines[idx:nxt]))
        if span > 1:
            for c in range(num, nxt_num):
                merged.add(str(c))
            chapters[str(num)] = text.strip()
        else:
            chapters[str(num)] = text.strip()
    if merged:
        warn(f"medhurst fused chapters (excluded from per-chapter comparisons): "
             f"{sorted(merged, key=int)}")
    return chapters, merged


# ------------------------------------------------------------- Tao: Chalmers
def parse_tao_chalmers_whole():
    lines = (RAW / "speculationsonm00laogoog.txt").read_text(
        encoding="utf-8", errors="replace").splitlines()
    start = next(i for i, l in enumerate(lines)
                 if re.match(r"\s*I\.\s*[—\-]\s*The Embodiment", l))
    text = clean_ocr("\n".join(lines[start:]))
    text = re.sub(r"(?im)^\s*TAU t.h king\.\s*\d*\s*$", " ", text)
    return {"whole": text.strip()}


# --------------------------------------------------------- Analects: Legge
def parse_analects_legge():
    books = json.loads((RAW / "analects_legge_wikisource.json").read_text(
        encoding="utf-8"))
    chapters = {}
    for rn in ROMAN20:
        raw = books[rn]
        # split on {{sc|Chapter}} N. markers first, then clean each part
        parts = re.split(r"\{\{sc\|Chapter\}\}\s*([IVX]+)\.", raw)
        for i in range(1, len(parts), 2):
            ch = parts[i]
            body = strip_wikitext(parts[i + 1])
            chapters[f"{rn}:{ch}"] = body.strip()
    return chapters


# ------------------------------------------------------------ Analects: Ku
def parse_analects_ku(legge_chapters):
    """Align Ku's numbered items to Legge's chapters with one global DP.

    Ku numbers his chapters 1..N within each book, but two book boundaries
    are lost to OCR and his counts run a little short of Legge's everywhere,
    so segment-to-book mapping by counts or whole-book TF-IDF is unreliable.
    Instead: concatenate all Legge chapters in book order and all Ku items in
    file order, and run a monotonic DP alignment on TF-IDF cosine similarity.
    The alignment itself reveals which Legge chapter each Ku item matches.
    """
    lines = (RAW / "ku.txt").read_text(encoding="utf-8", errors="replace").splitlines()
    starts = [i for i, l in enumerate(lines) if re.match(r"^\s*1\.\s", l)]
    # Ku items: numbered lines across the whole file, in order
    item_starts = [i for i, l in enumerate(lines) if re.match(r"^\s*\d+\.\s", l)]
    items = []
    for j, st in enumerate(item_starts):
        en = item_starts[j + 1] if j + 1 < len(item_starts) else len(lines)
        # skip items that fall before the first "1." restart (front matter)
        if st < starts[0]:
            continue
        items.append(clean_ocr("\n".join(lines[st:en])).strip())
    # Legge chapters in canonical order
    legge_keys = []
    for rn in ROMAN20:
        ks = [k for k in legge_chapters if k.startswith(rn + ":")]
        ks.sort(key=lambda kk: from_roman(kk.split(":")[1]))
        legge_keys.extend(ks)
    ldocs = [tokenize(legge_chapters[k]) for k in legge_keys]
    kdocs = [tokenize(it) for it in items]
    allv = tfidf_vectors(ldocs + kdocs)
    lv, kv = allv[:len(ldocs)], allv[len(ldocs):]
    sim = [[cosine(kv[j], lv[i]) for i in range(len(ldocs))]
           for j in range(len(items))]
    NEG = -1e9
    dp = [[NEG] * (len(ldocs) + 1) for _ in range(len(items) + 1)]
    bt = [[None] * (len(ldocs) + 1) for _ in range(len(items) + 1)]
    dp[0][0] = 0.0
    for j in range(len(items) + 1):
        for i in range(len(ldocs) + 1):
            if dp[j][i] == NEG:
                continue
            if j < len(items) and i < len(ldocs):
                s = sim[j][i] if sim[j][i] >= 0.10 else -0.05
                if dp[j][i] + s > dp[j + 1][i + 1]:
                    dp[j + 1][i + 1] = dp[j][i] + s
                    bt[j + 1][i + 1] = ("m", j, i)
            if i < len(ldocs) and dp[j][i] - 0.05 > dp[j][i + 1]:
                dp[j][i + 1] = dp[j][i] - 0.05
                bt[j][i + 1] = ("sl", j, i)
            if j < len(items) and dp[j][i] - 0.05 > dp[j + 1][i]:
                dp[j + 1][i] = dp[j][i] - 0.05
                bt[j + 1][i] = ("sk", j, i)
    j, i = len(items), len(ldocs)
    pairs = []
    while (j, i) != (0, 0):
        step = bt[j][i]
        if step is None:
            break
        kind, pj, pi = step
        if kind == "m" and sim[pj][pi] >= 0.10:
            pairs.append((legge_keys[pi], items[pj], sim[pj][pi]))
        j, i = pj, pi
    pairs.sort(key=lambda p: legge_keys.index(p[0]))
    chapters = {key: text for key, text, _ in pairs}
    sims = [s for _, _, s in pairs]
    if sims:
        sims_sorted = sorted(sims)
        report["ku_alignment"] = {
            "ku_items": len(items),
            "legge_chapters": len(legge_keys),
            "matched": len(pairs),
            "median_match_sim": sims_sorted[len(sims_sorted) // 2],
            "min_match_sim": sims_sorted[0],
        }
        warn(f"ku global alignment: {len(pairs)}/{len(items)} items matched to "
             f"Legge chapters; median sim {sims_sorted[len(sims_sorted)//2]:.2f}, "
             f"min {sims_sorted[0]:.2f}")
    return chapters


# ------------------------------------------------------- Analects: Soothill
# Soothill prints other renderings inline, keyed in his Abbreviations (p.116):
#   L. = Legge's Translation, Z. = Zottoli's, K. = Ku's, Couv. = Couvreur's,
#   C. = Commentary of Chutzu (Zhu Xi), Kuan. = the Mandarin version.
# G. and E. also occur; their key is not in the abbreviations list, so they
# are counted as unidentified quotations, not stripped.
QUOTERS = set("LZKC")
MULTI_QUOTERS = ("Couv.", "Kuan.")


def _split_sentences(text):
    """Split on sentence-ending punctuation, but do not split after a
    single-capital initial (L., Z., K., C.) or after Couv./Kuan., so that
    quoted renderings stay attached to their initial."""
    return re.split(r"(?<![A-Z]\.)(?<!Couv\.)(?<!Kuan\.)(?<=[.!?])\s+", text)


def strip_soothill_quotes(text):
    """Drop sentences that quote other translators / commentators."""
    parts = _split_sentences(text)
    kept = []
    for p in parts:
        s = p.strip()
        m = re.match(r"^([A-Z])\.\s+[A-Z\"]", s)
        if m and m.group(1) in QUOTERS:
            continue
        if any(s.startswith(q + " ") for q in MULTI_QUOTERS):
            continue
        kept.append(p)
    return " ".join(kept)


def count_soothill_quotes(text):
    """Measure (before stripping) how much of Soothill is other people's words."""
    sents = Counter()
    words = Counter()
    total_words = len(re.findall(r"[A-Za-z']+", text))
    for p in _split_sentences(text):
        s = p.strip()
        m = re.match(r"^([A-Z])\.\s+[A-Z\"]", s)
        if m and m.group(1) in QUOTERS:
            sents[m.group(1)] += 1
            words[m.group(1)] += len(re.findall(r"[A-Za-z']+", s))
            continue
        for q in MULTI_QUOTERS:
            if s.startswith(q + " "):
                sents[q] += 1
                words[q] += len(re.findall(r"[A-Za-z']+", s))
    return {"sentences": dict(sents), "words": dict(words),
            "total_words": total_words}


def parse_analects_soothill():
    lines = (RAW / "theanalectsofcon00sootuoft.txt").read_text(
        encoding="utf-8", errors="replace").splitlines()
    # BOOK markers: take the LAST occurrence of each numeral as the body start
    pos = {}
    for i, l in enumerate(lines):
        m = re.match(r"^\s*BOOK\s+([IVX]+)\.", l.strip())
        if m:
            pos[m.group(1)] = i
    assert len(pos) == 20, f"soothill books found: {len(pos)}"
    # end of translation: INDEX marker after book XX
    end = next(i for i, l in enumerate(lines)
               if i > pos["XX"] and l.strip().startswith("INDEX"))
    chapters = {}
    quote_totals = {"sentences": Counter(), "words": Counter(), "total_words": 0}
    for bi, rn in enumerate(ROMAN20):
        st = pos[rn]
        en = pos[ROMAN20[bi + 1]] if bi + 1 < 20 else end
        seg = lines[st:en]
        # chapters within the book: "CHAPTER N.—" lines
        ch_heads = [(i, m.group(1)) for i, l in enumerate(seg)
                    for m in [re.match(r"^\s*CHAPTER\s+([IVX]+)[\.\-—]", l.strip())]
                    if m]
        for k, (idx, ch) in enumerate(ch_heads):
            nxt = ch_heads[k + 1][0] if k + 1 < len(ch_heads) else len(seg)
            text = clean_ocr("\n".join(seg[idx:nxt]))
            q = count_soothill_quotes(text)
            quote_totals["total_words"] += q["total_words"]
            for key in ("sentences", "words"):
                for initial, n in q[key].items():
                    quote_totals[key][initial] += n
            text = strip_soothill_quotes(text)
            chapters[f"{rn}:{ch}"] = text.strip()
    report["soothill_quotes_raw"] = {
        "sentences": dict(quote_totals["sentences"]),
        "words": dict(quote_totals["words"]),
        "total_words": quote_totals["total_words"],
        "quoted_words": sum(quote_totals["words"].values()),
        "quoted_share_pct": round(
            100 * sum(quote_totals["words"].values()) / quote_totals["total_words"], 1),
    }
    return chapters


def word_count(text):
    return len(re.findall(r"[A-Za-z']+", text))


def main():
    data = {"tao": {}, "analects": {}}
    merged = {"tao": {}, "analects": {}}

    data["tao"]["legge"] = parse_tao_legge()
    data["tao"]["carus"], merged["tao"]["carus"] = parse_tao_carus()
    data["tao"]["medhurst"], merged["tao"]["medhurst"] = parse_tao_medhurst()
    data["tao"]["chalmers"] = parse_tao_chalmers_whole()

    data["analects"]["legge"] = parse_analects_legge()
    data["analects"]["ku"] = parse_analects_ku(data["analects"]["legge"])
    data["analects"]["soothill"] = parse_analects_soothill()

    # validation: word counts + cross-translator chapter-length correlation
    val = {}
    for work in ("tao", "analects"):
        val[work] = {}
        for tr, chs in data[work].items():
            wc = {k: word_count(v) for k, v in chs.items() if v.strip()}
            val[work][tr] = {
                "units": len(wc),
                "total_words": sum(wc.values()),
                "median_words": sorted(wc.values())[len(wc) // 2] if wc else 0,
                "min_words": min(wc.values()) if wc else 0,
                "max_words": max(wc.values()) if wc else 0,
            }
    # shared keys per work
    for work in ("tao", "analects"):
        keys = None
        for tr, chs in data[work].items():
            ks = set(k for k, v in chs.items() if v.strip())
            keys = ks if keys is None else keys & ks
        val[work]["shared_units_all_translators"] = len(keys) if keys else 0
        # Legge vs each other translator: shared keys
        lk = set(k for k, v in data[work]["legge"].items() if v.strip())
        for tr, chs in data[work].items():
            if tr == "legge":
                continue
            val[work][f"shared_legge_vs_{tr}"] = len(
                lk & set(k for k, v in chs.items() if v.strip()))

    # save chapters (strip empty)
    clean_data = {}
    for work, trs in data.items():
        clean_data[work] = {}
        for tr, chs in trs.items():
            clean_data[work][tr] = {k: v for k, v in chs.items() if v.strip()}
    (OUT / "chapters.json").write_text(json.dumps(clean_data, ensure_ascii=False),
                                        encoding="utf-8")
    report["validation"] = val
    report["merged"] = {w: {t: sorted(m, key=lambda x: (len(x), x))
                            for t, m in mm.items()} for w, mm in merged.items()}
    (OUT / "parse_report.json").write_text(json.dumps(report, indent=2),
                                           encoding="utf-8")
    print(json.dumps(val, indent=2))
    print("warnings:", len(report["warnings"]))


if __name__ == "__main__":
    main()
