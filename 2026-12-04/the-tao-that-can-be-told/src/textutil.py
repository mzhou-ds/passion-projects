#!/usr/bin/env python3
"""Shared text utilities: tokenizing, TF-IDF, cosine similarity, roman numerals."""
import math
import re
from collections import Counter

STOPWORDS = set("""a an the and or but if then else when while of to in on at by for with
from as is are was were be been being have has had do does did will would shall
should can could may might must i you he she it we they me him her us them my
your his its our their this that these those there here what which who whom
whose how why not no yes so such than too very just only also into out up down
over under again further once all any both each few more most other some such
no nor not only own same so than too very can will just don should now
one two three first second third said say says mr mrs ms dr st""".split())

TOKEN_RE = re.compile(r"[a-z]+(?:'[a-z]+)?")


def tokenize(text, stopwords=True):
    toks = TOKEN_RE.findall(text.lower())
    if stopwords:
        toks = [t for t in toks if t not in STOPWORDS and len(t) > 1]
    return toks


def tfidf_vectors(docs):
    """docs: list of token lists. Returns list of dicts token->tfidf weight (L2-normalized)."""
    n = len(docs)
    df = Counter()
    for toks in docs:
        for t in set(toks):
            df[t] += 1
    idf = {t: math.log((n + 1) / (c + 1)) + 1.0 for t, c in df.items()}
    vecs = []
    for toks in docs:
        tf = Counter(toks)
        v = {t: (c / len(toks)) * idf[t] for t, c in tf.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vecs.append({t: x / norm for t, x in v.items()})
    return vecs


def cosine(v1, v2):
    if len(v1) > len(v2):
        v1, v2 = v2, v1
    return sum(w * v2.get(t, 0.0) for t, w in v1.items())


ROMAN_MAP = [("M", 1000), ("CM", 900), ("D", 500), ("CD", 400), ("C", 100),
             ("XC", 90), ("L", 50), ("XL", 40), ("X", 10), ("IX", 9),
             ("V", 5), ("IV", 4), ("I", 1)]


def to_roman(n):
    out = []
    for sym, val in ROMAN_MAP:
        while n >= val:
            out.append(sym)
            n -= val
    return "".join(out)


def from_roman(s):
    s = s.upper()
    total = 0
    prev = 0
    for ch in reversed(s):
        val = dict(ROMAN_MAP).get(ch, 0)
        if val < prev:
            total -= val
        else:
            total += val
            prev = val
    return total


def levenshtein(a, b):
    if a == b:
        return 0
    la, lb = len(a), len(b)
    if la == 0:
        return lb
    if lb == 0:
        return la
    prev = list(range(lb + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[lb]


def clean_ocr(text):
    """Generic OCR clean-up: de-hyphenate, collapse whitespace, strip boilerplate."""
    text = re.sub(r"([a-z])-\n\s*([a-z])", r"\1\2", text)
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\u2014", " -- ").replace("\u2013", " -- ")
    lines = []
    for line in text.splitlines():
        s = re.sub(r"[ \t]+", " ", line.strip())
        if re.match(r"^Digitized by", s):
            continue
        if re.match(r"^\d{1,4}$", s):  # bare page numbers
            continue
        lines.append(s)
    return "\n".join(lines)


def strip_wikitext(text):
    """Remove {{templates}} (nested), [[links]], and '' markup from Wikisource wikitext."""
    out = []
    i = 0
    n = len(text)
    while i < n:
        if text.startswith("{{", i):
            depth = 0
            j = i
            while j < n:
                if text.startswith("{{", j):
                    depth += 1
                    j += 2
                elif text.startswith("}}", j):
                    depth -= 1
                    j += 2
                    if depth == 0:
                        break
                else:
                    j += 1
            i = j
        elif text.startswith("[[", i):
            j = text.find("]]", i)
            if j == -1:
                break
            inner = text[i + 2:j]
            if "|" in inner:
                inner = inner.split("|", 1)[1]
            if inner.startswith(":"):
                inner = ""
            out.append(inner)
            i = j + 2
        else:
            out.append(text[i])
            i += 1
    s = "".join(out)
    s = s.replace("'''", "").replace("''", "")
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"[ \t]+", " ", s)
    return s
