"""Who says sorry? Canada Hansard vs US Congressional Record (House only).

Parts:
1. Politeness / address / heckling lexicon rates per 10k words, day-bootstrap CIs.
2. Apology taxonomy: every sorry/apolog* context classified by transparent rules.
3. Fightin' words (Monroe et al. log-odds with informative prior).
4. Multinomial Naive Bayes country classifier, leave-one-day-out.
5. Canada only: Oral Questions (Question Period) vs the rest of the day.
Outputs data/findings.json, data/day_counts.csv, data/apology_contexts.csv, charts/.
"""
import gzip, json, math, re, collections
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
RAW, DATA, CH = ROOT / "data" / "raw_text", ROOT / "data", ROOT / "charts"
rng = np.random.default_rng(7)
CA_C, US_C = "#c0392b", "#2471a3"

LEXICON = {
    "sorry": r"\bsorry\b",
    "apologize/apology": r"\bapolog\w+",
    "thank you / thanks": r"\bthank(?:s| you|ful)?\b|\bthanking\b",
    "please": r"\bplease\b",
    "welcome": r"\bwelcome\b",
    "congratulations": r"\bcongratulat\w+",
    "my friend": r"\bmy (?:honourable |honorable |good |dear )?friend\b",
    "my colleague": r"\bmy (?:honourable |honorable )?colleague\b",
    "honourable/honorable": r"\bhonou?rable\b",
    "Mr./Madam Speaker": r"\b(?:mr|madam|mrs|ms)\.?\s+speaker\b",
    "shame": r"\bshame(?:ful)?\b",
    "heckle markers (transcribed)": r"hear, hear|oh, oh|some hon\. members|[\(\[]laughter|[\(\[]applause",
    "I yield": r"\bi yield\b",
    "constituents": r"\bconstituents?\b",
    "hard-working": r"\bhard[- ]?working\b",
    "families": r"\bfamilies\b",
    "the people (invoked)": r"\bcanadians?\b|\bamericans?\b",
    "hon. member (CA address)": r"\bhon\. members?\b",
    "gentleman/woman from (US address)": r"\bgentle(?:man|woman|lady) from\b",
    "freedom": r"\bfreedom\b",
    "government": r"\bgovernment\b",
    "taxpayers": r"\btaxpayers?\b",
}
WORD = re.compile(r"[a-z][a-z'\-]*")


def load_days():
    days = []
    for f in sorted(RAW.glob("*.txt.gz")):
        text = gzip.open(f, "rt", encoding="utf-8").read()
        lines = text.splitlines()
        date = lines[0].replace("#DATE ", "")
        body = "\n".join(lines[2:])
        if f.name.startswith("ca_"):
            # strip "[Section] Speaker ::" prefixes (speaker labels contain colons,
            # so split on the " :: " separator, not on the first colon)
            clean = "\n".join(l.split(" :: ", 1)[1] if " :: " in l else l
                               for l in body.splitlines())
            country = "CA"
        else:
            # strip repeated granule headers/footers from the Record text
            clean = re.sub(r"Congressional Record, Volume \d+ Issue \d+ \([^)]*\)", " ", body)
            clean = re.sub(r"\[Congressional Record Volume[^]]*\]", " ", clean)
            clean = re.sub(r"\[Pages? H[\d\-]+\]|\[\[Page H\d+\]\]|\[House\]", " ", clean)
            clean = re.sub(r"From the Congressional Record Online[^\n]*", " ", clean)
            clean = re.sub(r"_{5,}", " ", clean)
            country = "US"
        days.append(dict(file=f.name, country=country, date=date,
                         text=clean, raw=body, words=len(WORD.findall(clean.lower()))))
    return days


def rates(days):
    rows = []
    for d in days:
        low = d["text"].lower()
        row = dict(file=d["file"], country=d["country"], date=d["date"], words=d["words"])
        for k, pat in LEXICON.items():
            row[k] = len(re.findall(pat, low))
        rows.append(row)
    return pd.DataFrame(rows)


def boot_ratio(df, term, B=4000):
    """Ratio CA/US of pooled rate; bootstrap resampling whole days."""
    ca, us = df[df.country == "CA"], df[df.country == "US"]
    if ca[term].sum() == 0 or us[term].sum() == 0:
        return float("nan"), float("nan"), float("nan")
    point = (ca[term].sum() / ca.words.sum()) / (us[term].sum() / us.words.sum())
    ratios = []
    for _ in range(B):
        a = ca.iloc[rng.integers(0, len(ca), len(ca))]
        b = us.iloc[rng.integers(0, len(us), len(us))]
        if b[term].sum() and a[term].sum():
            ratios.append((a[term].sum() / a.words.sum()) / (b[term].sum() / b.words.sum()))
    lo, hi = np.percentile(ratios, [2.5, 97.5])
    return point, lo, hi


# ---- apology taxonomy -------------------------------------------------------
def classify(ctx):
    c = " " + ctx.lower() + " "
    if re.search(r"\b(will not|won't|hasn't|has not|never|refus\w+ to|stop|quit|not going to|does not|doesn't|did not|didn't)\b[^.]{0,40}\bapolog", c):
        return "refused / anti-apology (won't or stop apologizing)"
    if re.search(r"\b(should|must|needs? to|demand\w*|call\w* on|ask\w*|owe\w*|when will|going to)\b[^.]{0,60}\bapolog", c) \
       or re.search(r"\bapolog\w+ (?:to|for) (?:the|canadians|americans|this|that|his|her|their)\b", c) and "i apolog" not in c and "we apolog" not in c:
        return "demanded apology (someone else should)"
    if re.search(r"\b(i|we)(?:'m| am| are) (?:so |very )?sorry,? but\b|sorry, not sorry|i am sorry,? (?:i|the|that is|but)|sorry to interrupt", c):
        return "procedural / rhetorical sorry (sorry, but...)"
    if re.search(r"\b(i|we) (?:am |'m |are |want to |would like to |must |do )?(?:sincerely |deeply |formally )?apolog", c) \
       or re.search(r"\b(i|we)(?:'m| am| are) (?:so |very |deeply |truly )?sorry\b", c) \
       or re.search(r"\bmy apolog\w+\b|\boffer (?:my|our|an) apolog", c):
        return "self-apology (speaker says sorry)"
    if re.search(r"sorry to (?:say|report|see|hear)|sorry state|sorry excuse|sorry record|sorry sight|sorry affair|sorry chapter|feels? sorry|sorry for (?:them|him|her|those)", c):
        return "regret about a state of affairs"
    if re.search(r"\bapology\b|\bapologies\b", c):
        return "apology as noun / historical / quoted"
    return "other / procedural"


def apology_contexts(days):
    rows = []
    for d in days:
        text = re.sub(r"\s+", " ", d["text"])
        for m in re.finditer(r"\b(?:sorry|apolog\w+)\b", text, re.I):
            ctx = text[max(0, m.start() - 180): m.end() + 180]
            rows.append(dict(country=d["country"], date=d["date"], word=m.group(0).lower(),
                             category=classify(ctx), context=ctx))
    return pd.DataFrame(rows)


# ---- fightin' words + naive bayes -------------------------------------------
STOP = set("the of and to in a is that for it on with as be are this i we you he she they"
            " have has had will would can could should not but from at by an or if my our"
            " their his her its there been were was do does did so than then into about over"
            " after before more other some such only also just like out up down who what when"
            " where which while all any each".split())


def vocab(days):
    cnt = {"CA": collections.Counter(), "US": collections.Counter()}
    per_day = []
    for d in days:
        toks = [t for t in WORD.findall(d["text"].lower()) if t not in STOP and len(t) > 2]
        c = collections.Counter(toks)
        per_day.append((d["country"], c))
        cnt[d["country"]].update(c)
    return cnt, per_day


def fightin(cnt, top=18):
    a, b = cnt["CA"], cnt["US"]
    words = [w for w in set(a) | set(b) if a[w] + b[w] >= 80]
    na, nb = sum(a.values()), sum(b.values())
    alpha0 = 1000.0
    scores = []
    for w in words:
        aw = alpha0 * (a[w] + b[w]) / (na + nb)
        lo = math.log((a[w] + aw) / (na + alpha0 - a[w] - aw)) - \
             math.log((b[w] + aw) / (nb + alpha0 - b[w] - aw))
        var = 1 / (a[w] + aw) + 1 / (b[w] + aw)
        scores.append((w, lo / math.sqrt(var), a[w], b[w]))
    scores.sort(key=lambda x: x[1])
    return scores[:top], scores[-top:][::-1]


def naive_bayes(per_day):
    """Leave-one-day-out multinomial NB on content words."""
    correct = 0
    for i, (label, held) in enumerate(per_day):
        cnt = {"CA": collections.Counter(), "US": collections.Counter()}
        ndoc = collections.Counter()
        for j, (lab, c) in enumerate(per_day):
            if j != i:
                cnt[lab].update(c); ndoc[lab] += 1
        vocab_size = len(set(cnt["CA"]) | set(cnt["US"]))
        score = {}
        for lab in ("CA", "US"):
            tot = sum(cnt[lab].values())
            s = math.log(ndoc[lab] / sum(ndoc.values()))
            for w, k in held.items():
                s += k * math.log((cnt[lab][w] + 1) / (tot + vocab_size))
            score[lab] = s
        correct += max(score, key=score.get) == label
    return correct, len(per_day)


# ---- Canada Question Period split -------------------------------------------
def qp_split(days):
    out = {}
    for part in ("Oral Questions", "rest"):
        texts = []
        for d in days:
            if d["country"] != "CA":
                continue
            for line in d["raw"].splitlines():
                m = re.match(r"\[([^\]]*)\]", line)
                if not m or " :: " not in line:
                    continue
                is_qp = "oral questions" in m.group(1).lower()
                if (part == "Oral Questions") == is_qp:
                    texts.append(line.split(" :: ", 1)[1])
        text = " ".join(texts).lower()
        w = len(WORD.findall(text))
        out[part] = dict(words=w, **{k: len(re.findall(p, text)) / w * 1e4
                                      for k, p in LEXICON.items()})
    return out


def main():
    all_days = load_days()
    days = [d for d in all_days if not (d["country"] == "US" and d["words"] > 150000)]
    df = rates(days)
    df.to_csv(DATA / "day_counts.csv", index=False)
    ca, us = df[df.country == "CA"], df[df.country == "US"]
    F = dict(ca_days=len(ca), us_days=len(us), ca_words=int(ca.words.sum()),
             us_words=int(us.words.sum()),
             ca_date_range=[ca.date.min(), ca.date.max()],
             us_date_range=[us.date.min(), us.date.max()], lexicon={})
    for term in LEXICON:
        r, lo, hi = boot_ratio(df, term)
        F["lexicon"][term] = dict(
            ca_per10k=ca[term].sum() / ca.words.sum() * 1e4,
            us_per10k=us[term].sum() / us.words.sum() * 1e4,
            ca_n=int(ca[term].sum()), us_n=int(us[term].sum()),
            ratio_ca_us=r, ci=[lo, hi])
    F["excluded_bill_text_days"] = [d["date"] for d in all_days if d not in days]
    # sensitivity: apology-family ratio with the bill-text days included
    df_all = rates(all_days); df_all["fam"] = df_all[["sorry", "apologize/apology"]].sum(axis=1)
    r, lo, hi = boot_ratio(df_all, "fam")
    F["sensitivity_all_days_ratio"] = dict(ratio=r, ci=[lo, hi])
    F["apology_family"] = {}
    for fam, terms in [("sorry+apolog*", ["sorry", "apologize/apology"])]:
        tmp = df.copy(); tmp["fam"] = tmp[terms].sum(axis=1)
        r, lo, hi = boot_ratio(tmp, "fam")
        F["apology_family"][fam] = dict(
            ca_per10k=tmp[tmp.country == "CA"].fam.sum() / ca.words.sum() * 1e4,
            us_per10k=tmp[tmp.country == "US"].fam.sum() / us.words.sum() * 1e4,
            ratio_ca_us=r, ci=[lo, hi])

    ctx = apology_contexts(days)
    ctx.to_csv(DATA / "apology_contexts.csv", index=False)
    words = {"CA": F["ca_words"], "US": F["us_words"]}
    F["taxonomy"] = {}
    for (country, cat), g in ctx.groupby(["country", "category"]):
        F["taxonomy"].setdefault(cat, {})[country] = dict(
            n=len(g), per10k=len(g) / words[country] * 1e4,
            share=len(g) / (ctx.country == country).sum())

    cnt, per_day = vocab(days)
    us_words_top, ca_words_top = fightin(cnt)
    F["fightin_us"] = [dict(word=w, z=z, ca=a, us=b) for w, z, a, b in us_words_top]
    F["fightin_ca"] = [dict(word=w, z=z, ca=a, us=b) for w, z, a, b in ca_words_top]
    correct, total = naive_bayes(per_day)
    F["nb"] = dict(correct=correct, total=total, acc=correct / total)
    F["qp"] = qp_split(days)
    # where in the Canadian day do apology mentions live, and what kind are they?
    qp_w, rest_w = F["qp"]["Oral Questions"]["words"], F["qp"]["rest"]["words"]
    F["qp"]["word_share"] = qp_w / (qp_w + rest_w)
    F["qp"]["apology_mention_share"] = (
        F["qp"]["Oral Questions"]["apologize/apology"] * qp_w /
        (F["qp"]["Oral Questions"]["apologize/apology"] * qp_w +
         F["qp"]["rest"]["apologize/apology"] * rest_w))
    # per-day heckle vs thanks (for scatter + correlation)
    F["day_scatter"] = [dict(country=r["country"],
                             thanks=r["thank you / thanks"] / r["words"] * 1e4,
                             heckle=r["heckle markers (transcribed)"] / r["words"] * 1e4)
                        for r in df.to_dict("records")]
    (DATA / "findings.json").write_text(json.dumps(F, indent=1, default=float))
    make_charts(F, df)
    print(json.dumps({k: F[k] for k in ("ca_days", "us_days", "ca_words", "us_words",
                                         "apology_family", "nb")}, indent=1))
    for term, v in F["lexicon"].items():
        print(f"{term:26s} CA {v['ca_per10k']:7.2f}  US {v['us_per10k']:7.2f}  "
              f"ratio {v['ratio_ca_us']:.2f} [{v['ci'][0]:.2f},{v['ci'][1]:.2f}]")
    print("\ntaxonomy:")
    for cat, v in F["taxonomy"].items():
        print(cat, {k: (x["n"], round(x["share"], 3)) for k, x in v.items()})
    print("\nCA words:", [x["word"] for x in F["fightin_ca"]])
    print("US words:", [x["word"] for x in F["fightin_us"]])
    print("\nQP words share:", F["qp"]["Oral Questions"]["words"] /
          (F["qp"]["Oral Questions"]["words"] + F["qp"]["rest"]["words"]))
    for k in ("sorry", "apologize/apology", "thank you / thanks", "shame", "heckle markers (transcribed)"):
        print(k, "QP", round(F["qp"]["Oral Questions"][k], 2), "rest", round(F["qp"]["rest"][k], 2))


def make_charts(F, df):
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    # 1 forest plot of ratios
    terms = sorted([t for t in F["lexicon"] if F["lexicon"][t]["ratio_ca_us"] == F["lexicon"][t]["ratio_ca_us"]], key=lambda t: F["lexicon"][t]["ratio_ca_us"])
    fig, ax = plt.subplots(figsize=(8.5, 6.2))
    for i, t in enumerate(terms):
        v = F["lexicon"][t]
        ax.errorbar(v["ratio_ca_us"], i, xerr=[[v["ratio_ca_us"] - v["ci"][0]],
                                               [v["ci"][1] - v["ratio_ca_us"]]],
                    fmt="o", color=CA_C if v["ratio_ca_us"] > 1 else US_C, capsize=3)
    ax.set_xscale("log"); ax.axvline(1, color="k", lw=0.8)
    ax.set_yticks(range(len(terms)), terms)
    ax.set_xlabel("rate in Canada ÷ rate in US (per word, log scale)  →  more Canadian")
    ax.set_title("Same language, different legislature: word-rate ratios\n"
                 "Canada House of Commons vs US House, 2023–24 (95% day-bootstrap CI)")
    fig.tight_layout(); fig.savefig(CH / "01_ratio_forest.png", dpi=200); plt.close(fig)
    # 2 taxonomy stacked shares
    cats = ["self-apology (speaker says sorry)",
            "procedural / rhetorical sorry (sorry, but...)",
            "demanded apology (someone else should)",
            "refused / anti-apology (won't or stop apologizing)",
            "apology as noun / historical / quoted",
            "regret about a state of affairs", "other / procedural"]
    cat_colors = dict(zip(cats, ["#2e7d5b", "#95a5a6", CA_C, US_C, "#7d5ba6", "#b08968", "#d5d8dc"]))
    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    for j, country in enumerate(("CA", "US")):
        left = 0
        for cat in cats:
            share = F["taxonomy"][cat].get(country, {}).get("share", 0)
            ax.barh(j, share, left=left, color=cat_colors[cat], label=cat if j == 0 else None)
            if share > 0.07:
                ax.text(left + share / 2, j, f"{share:.0%}", ha="center", va="center",
                        color="white", fontsize=9)
            left += share
    ax.set_yticks([0, 1], ["Canada", "US"]); ax.set_xlim(0, 1)
    ax.set_xlabel("share of all sorry/apolog* mentions")
    ax.set_title("What an apology mention is actually doing")
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.32), ncol=2)
    fig.tight_layout(); fig.savefig(CH / "02_apology_taxonomy.png", dpi=200); plt.close(fig)
    # 3 fightin words
    fig, axes = plt.subplots(1, 2, figsize=(9, 5.6), sharey=True)
    for ax, key, color, title in [(axes[0], "fightin_ca", CA_C, "more Canadian"),
                                  (axes[1], "fightin_us", US_C, "more American")]:
        items = F[key][::-1]
        ax.barh([x["word"] for x in items], [abs(x["z"]) for x in items], color=color)
        ax.set_title(title); ax.set_xlabel("|log-odds z|")
    fig.suptitle("Fightin' words: most country-distinctive vocabulary")
    fig.tight_layout(); fig.savefig(CH / "03_fightin_words.png", dpi=200); plt.close(fig)
    # 4 thanks vs heckle scatter by day
    fig, ax = plt.subplots(figsize=(7.5, 5))
    for country, color in (("CA", CA_C), ("US", US_C)):
        pts = [p for p in F["day_scatter"] if p["country"] == country]
        ax.scatter([p["thanks"] for p in pts], [p["heckle"] for p in pts],
                   label=country, color=color, alpha=0.75)
    ax.set_xlabel("thank* per 10k words (that sitting day)")
    ax.set_ylabel("heckle/laughter/applause markers per 10k words")
    ax.set_title("Polite and rowdy are not opposites: each dot is one sitting day")
    ax.legend(); fig.tight_layout()
    fig.savefig(CH / "04_thanks_vs_heckle.png", dpi=200); plt.close(fig)
    # 5 QP vs rest
    keys = ["sorry", "apologize/apology", "thank you / thanks", "shame",
            "heckle markers (transcribed)", "my friend"]
    x = np.arange(len(keys)); w = 0.38
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    ax.bar(x - w / 2, [F["qp"]["Oral Questions"][k] for k in keys], w,
           label="Oral Questions (Question Period)", color=CA_C)
    ax.bar(x + w / 2, [F["qp"]["rest"][k] for k in keys], w,
           label="rest of the Canadian day", color="#e5989b")
    ax.set_xticks(x, keys, rotation=18, ha="right"); ax.set_ylabel("per 10k words")
    ax.set_title("Canada's two registers: Question Period vs everything else")
    ax.legend(fontsize=9); fig.tight_layout()
    fig.savefig(CH / "05_question_period.png", dpi=200); plt.close(fig)


if __name__ == "__main__":
    main()
