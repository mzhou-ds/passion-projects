"""Analysis for the SEP census. Writes category/flagship tables + summary.json."""
import json
import os
import re
from collections import Counter

import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(ROOT, "data")
TODAY = pd.Timestamp("2026-12-22")
FOUNDING = pd.Timestamp("1995-09-14")  # first entries (Frege, Turing Machines)

df = pd.read_csv(
    os.path.join(DATA, "entries.csv"),
    parse_dates=["orig_date", "curr_date", "rev_date"],
)
df["last_touch"] = df[["curr_date", "rev_date"]].max(axis=1)
df["stale_years"] = (TODAY - df.last_touch).dt.days / 365.25
df["replaced_years"] = (df.curr_date - df.orig_date).dt.days / 365.25
# Mirror PDF extraction inflates a handful of entries (validated against live
# pages: typical ratio 1.03, worst outliers >3x). Cap at 45k for totals;
# medians are unaffected either way.
df["words_capped"] = df.words.clip(upper=45000)
df["arrival_years"] = (df.orig_date - FOUNDING).dt.days / 365.25


def split_authors(s):
    return [p.strip() for p in re.split(r",| and ", str(s)) if p.strip()]


df["author_list"] = df.authors.map(split_authors)
df["n_authors"] = df.author_list.map(len)

slug, title = df.slug, df.title.str.lower()


def sub(pat):
    return slug.str.contains(pat, regex=True) | title.str.contains(pat, regex=True)


# Keyword classification on slug + title. Rules are deliberately narrow and
# printed in full so anyone can audit them. Categories overlap (an entry can
# be both Chinese and Ethics); shares are of the whole encyclopedia.
CATS = {
    "Chinese": r"chinese|confuc|daoism|daoist|laozi|zhuangzi|mencius|xunzi|mohis|zhu-xi|wang-yangming|song-ming|huainanzi|liezi|yang-zhu|dong-zhongshu|cheng-hao|cheng-yi|lu-jiuyuan|dai-zhen|kang-youwei|liang-qichao|mou-zongsan|feng-youlan|hu-shi|huayan|tiantai|chan-buddhism|wang-chong|guo-xiang|wang-bi|zhang-zai|zhou-dunyi|shao-yong|huang-zongxi|wang-fuzhi|li-zhi|tang-junyi|legalism-in-chinese|neo-daoism|han-dynasty",
    "Indian / Buddhist / Hindu / Jain": r"buddh|hindu|indian|jain|vedanta|sankhya|samkhya|nyaya|madhyamaka|yogacara|abhidharma|nagarjuna|vasubandhu|dharmakirti|shankara|ramanuja|tibetan|tantra|mimamsa|vaisheshika|carvaka|lokayata|ashvaghosha|dignaga|kumarila|prabhakara|jayanta|udayana|gangesa|ratnakirti|mahayana|theravada|buddha|aryadeva|bhaviveka|candrakirti|shantideva|atisha|tsongkhapa|gorampa|sakya|kautilya|panini|bhartrhari|abhinavagupta|madhva|vivekananda|aurobindo|radhakrishnan|gandhi|ambedkar|krishnamurti|language-india|perception-india|personhood-india|naturalism-india|logic-india|epistemology-india|concept-emotion-india|literal-nonliteral-india|mind-indian|ethics-indian|-india|twotruths-india",
    "Japanese / Korean": r"japanese|korean|kyoto-school|nishida|watsuji|tanabe|miki-kiyoshi|tosaka|yi-hwang|dasan|wonhyo|chinul|kokugaku|motoori|ito-jinsai|ogyu|sorai|nakae|ando-shoeki|fukuzawa|dogen|shinran|nichiren|kukai|saicho|honen|eisai|bankei|hakuin|nishitani|kuki|nishi-amane",
    "Islamic / Arabic": r"islam|arabic|ibn-|al-ghazali|al-farabi|al-kindi|al-razi|sufi|kalam|mutazil|ashari|avicenna|averroes|ghazali|farabi|kindi|mulla-sadra|suhrawardi|muslim|quran|sharia|falsafa|baghdad|abu-|khunaji|abhari|katibi|taftazani|jurjani|dawani|shirazi|isfahani|nasir-al-din|khwarizmi|biruni",
    "Jewish": r"jewish|judaism|maimonides|saadya|gersonides|crescas|kabbalah|talmud|hasdai|ibn-gabirol|judah-halevi|mendelssohn|rosenzweig|buber|soloveitchik|abrabanel|albo|delmedigo|levinas|hermann-cohen|baeck|heschel|fackenheim",
    "African / Africana": r"african|africana|ubuntu|negritude|fanon|wiredu|appiah|achebe|oruka|senghor|cesaire|du-bois|douglass|yoruba|akan|ethiopian|zera-yacob|nkrumah|nyerere|gyekye|hountondji|mudimbe|charles-mills|tommy-shelby|moody-adams|lewis-gordon|george-yancy|bell-hooks|crenshaw",
    "Latin American": r"latin-american|latin-america|latinx|mexican|aztec|nahua|liberation-theology|bolivar|vasconcelos|dussel|mignolo|peruvian|brazilian|argentin|chilean|inca|quijano|lugones|anzaldua|grosfoguel|kusch|scannone|leopoldo-zea|frondizi|salazar-bondy|luis-villoro|sanchez-vazquez|rivera-cusicanqui|garcia-linera|guevara|jose-marti|octavio-paz|borges",
    "Feminist / gender": r"feminis|feminism|gender|patriarchy|intersectional|queer|transgender",
    "Logic / formal": r"^logic|logic-|modal-logic|proof-theory|set-theory|computab|recursion|model-theory|type-theory|category-theory|incompleteness|lambda-calculus|decision-theory|game-theory|probability",
    "Ethics": r"ethic|moral|virtue|utilitarian|deontolog|consequential|metaethic",
    "Mind / consciousness": r"consciousness|philosophy-of-mind|qualia|intentionality|phenomenal|zombies|dualism|physicalism|functionalism|mind-body|mental-",
    "Epistemology": r"epistem|knowledge|justification|skeptic|testimony",
    "Metaphysics": r"metaphys|ontology|possible-worlds|causation|universals",
    "Political": r"political|justice|democracy|liberalism|rights|sovereignty|citizenship|equality|liberty",
    "Aesthetics": r"aesthetic|beauty|philosophy-of-art|philosophy-of-music|philosophy-of-literature|philosophy-of-film",
    "Religion / theology": r"religion|religious|theology|theism|atheis|miracle|afterlife|trinity|incarnation",
    "Science": r"philosophy-of-science|scientific|biology|physics|chemistry|evolution|quantum|relativity|genetics|medicine|psychology|economics",
    "Language": r"philosophy-of-language|linguistic|semantics|pragmatics|metaphor|speech-acts|truth",
    "Ancient Greek / Roman": r"ancient|greek|plato|aristotle|socrates|stoic|epicure|pyrrhon|sophist|presocratic|hellenistic|plotinus|proclus",
    "Medieval": r"medieval|scholastic|aquinas|scotus|ockham|anselm|abelard|bonaventure",
}
# Known false positives from substring matching, removed by hand.
EXCLUDE = {
    "Chinese": {"chinese-room"},  # Searle's argument, not Chinese philosophy
    "Indian / Buddhist / Hindu / Jain": {"paradox-zeno", "zeno-elea"},
}
masks = {}
for name, pat in CATS.items():
    m = sub(pat)
    if name in EXCLUDE:
        m &= ~slug.isin(EXCLUDE[name])
    masks[name] = m
east = masks["Chinese"] | masks["Indian / Buddhist / Hindu / Jain"] | masks["Japanese / Korean"]
masks["East (Chinese + Indian/Buddhist + Japanese/Korean)"] = east

total_words = df.words_capped.sum()
cat_rows = []
for name, m in masks.items():
    s = df[m]
    cat_rows.append(
        {
            "category": name,
            "entries": int(m.sum()),
            "entry_share_pct": round(m.mean() * 100, 2),
            "words_m": round(s.words_capped.sum() / 1e6, 3),
            "word_share_pct": round(s.words_capped.sum() / total_words * 100, 2),
            "median_arrival_year": int(s.orig_date.dt.year.median()),
            "median_words": float(s.words.median()),
            "median_stale_years": round(float(s.stale_years.median()), 2),
        }
    )
cat = pd.DataFrame(cat_rows).sort_values("words_m", ascending=False)
cat.to_csv(os.path.join(DATA, "category_summary.csv"), index=False)
print(cat.to_string())

# Flagship arrival: years from founding to first entry.
FLAGSHIP = [
    ("frege", "West"), ("russell", "West"), ("kierkegaard", "West"),
    ("nietzsche", "West"), ("aquinas", "West"), ("augustine", "West"),
    ("james", "West"), ("hume", "West"), ("spinoza", "West"),
    ("locke", "West"), ("mill", "West"), ("emerson", "West"),
    ("wittgenstein", "West"), ("marx", "West"), ("plato", "West"),
    ("beauvoir", "West"), ("berkeley", "West"), ("thoreau", "West"),
    ("socrates", "West"), ("arendt", "West"), ("leibniz", "West"),
    ("rawls", "West"), ("wollstonecraft", "West"), ("aristotle", "West"),
    ("descartes", "West"), ("hobbes", "West"), ("anscombe", "West"),
    ("voltaire", "West"), ("kant", "West"), ("rousseau", "West"),
    ("heidegger", "West"), ("dewey", "West"),
    ("zhuangzi", "East"), ("laozi", "East"), ("confucius", "East"),
    ("mencius", "East"), ("xunzi", "East"), ("nagarjuna", "East"),
    ("buddha", "East"), ("wang-yangming", "East"), ("zhu-xi", "East"),
    ("shankara", "East"),
    ("maimonides", "Islamic/Jewish"), ("al-ghazali", "Islamic/Jewish"),
    ("ibn-sina", "Islamic/Jewish"), ("ibn-rushd", "Islamic/Jewish"),
]
flag = df.set_index("slug").loc[[s for s, _ in FLAGSHIP]].reset_index()
flag["group"] = [g for _, g in FLAGSHIP]
flag = flag[["slug", "title", "group", "orig_date", "arrival_years", "words", "stale_years"]]
flag.to_csv(os.path.join(DATA, "flagship.csv"), index=False)
print(flag.groupby("group").arrival_years.median())

# Notable absences: checked against the full contents census.
ABSENT = ["sun-tzu", "han-feizi", "fanon", "appiah", "wiredu", "nozick",
          "freud", "atheism", "capital-punishment",
          "care-ethics", "ubuntu", "dogen", "martin-luther-king"]
absent = {s: bool(s not in set(df.slug)) for s in ABSENT}
print("absent:", absent)

# Growth by period and East share of new entries.
df["period"] = pd.cut(
    df.orig_date.dt.year, [1994, 2000, 2008, 2016, 2026],
    labels=["1995-2000", "2001-2008", "2009-2016", "2017-2026"],
)
df["is_east"] = east
period = df.groupby("period", observed=True).agg(
    entries=("slug", "size"), east_share=("is_east", "mean"),
    median_words=("words", "median"), mean_authors=("n_authors", "mean"),
)
print(period)

# Authors.
counts = Counter(a for lst in df.author_list for a in lst)
author_stats = {
    "unique_authors": len(counts),
    "solo_share_pct": round((df.n_authors == 1).mean() * 100, 1),
    "mean_authors": round(float(df.n_authors.mean()), 2),
    "authors_one_entry_pct": round(
        sum(1 for v in counts.values() if v == 1) / len(counts) * 100, 1
    ),
    "top_authors": counts.most_common(10),
}

# Demand vs shelf.
demand = pd.read_csv(os.path.join(DATA, "demand_roster.csv"))
dem = demand.merge(df[["slug", "words", "orig_date", "arrival_years"]], on="slug", how="left")
dem["words_per_1k_views"] = dem.words / (dem.pageviews_mo / 1000)
dem.to_csv(os.path.join(DATA, "demand_joined.csv"), index=False)
rho, p = stats.spearmanr(dem.dropna(subset=["words"]).pageviews_mo,
                         dem.dropna(subset=["words"]).words)
print("demand vs words spearman", rho, p)
print(dem.sort_values("words_per_1k_views")[
    ["article", "pageviews_mo", "words", "words_per_1k_views"]].to_string())

# OLS: log words on arrival year, authors, East indicator.
reg = df.dropna(subset=["words"]).copy()
X = np.column_stack([
    np.ones(len(reg)), reg.orig_date.dt.year - 1995, reg.n_authors,
    reg.is_east.astype(float),
])
y = np.log(reg.words)
beta, *_ = np.linalg.lstsq(X, y, rcond=None)
resid = y - X @ beta
se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * (resid @ resid) / (len(y) - 4))
print("log-words OLS beta", beta, "se", se)

unw = pd.read_csv(os.path.join(DATA, "projected_unwritten.csv"))
summary = {
    "entries": int(len(df)),
    "words_matched": int(df.words.notna().sum()),
    "total_words_capped_m": round(total_words / 1e6, 2),
    "median_words": float(df.words.median()),
    "median_arrival_year": int(df.orig_date.dt.year.median()),
    "east_entries": int(east.sum()),
    "east_word_share_pct": round(df[east].words_capped.sum() / total_words * 100, 2),
    "east_median_arrival": int(df[east].orig_date.dt.year.median()),
    "chinese_median_arrival": int(df[masks["Chinese"]].orig_date.dt.year.median()),
    "logic_words_m": round(df[masks["Logic / formal"]].words_capped.sum() / 1e6, 3),
    "east_words_m": round(df[east].words_capped.sum() / 1e6, 3),
    "projected_unwritten": int(len(unw)),
    "replaced_over_1y": int((df.replaced_years > 1).sum()),
    "median_stale_years": round(float(df.stale_years.median()), 2),
    "stale_over_10y_pct": round(float((df.stale_years > 10).mean() * 100), 1),
    "never_revised_pct": round(float(df.rev_date.isna().mean() * 100), 1),
    "demand_words_spearman": round(float(rho), 3),
    "demand_words_p": round(float(p), 3),
    "absent": absent,
    "authors": author_stats,
    "period": period.reset_index().to_dict("records"),
    "ols_log_words": {"beta": beta.round(4).tolist(), "se": se.round(4).tolist()},
    "oldest_untouched": df.nlargest(10, "stale_years")[
        ["slug", "title", "stale_years"]].round(1).to_dict("records"),
    "longest_capped": df.nlargest(10, "words")[
        ["slug", "title", "words"]].to_dict("records"),
    "shortest": df.nsmallest(10, "words")[
        ["slug", "title", "words"]].to_dict("records"),
    "first_20": df.nsmallest(20, "orig_date")[
        ["slug", "title", "orig_date"]].assign(
        orig_date=lambda d: d.orig_date.dt.strftime("%Y-%m-%d")).to_dict("records"),
}
json.dump(summary, open(os.path.join(DATA, "summary.json"), "w"), indent=2, default=str)
df.drop(columns=["author_list"]).to_csv(
    os.path.join(DATA, "entries_classified.csv"), index=False)
print(json.dumps(summary, indent=2, default=str)[:3000])
