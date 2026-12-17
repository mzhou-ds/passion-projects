"""Analyze the Hugging Face download census.

Cuts:
  1. Concentration (top-N shares, Gini, effective number of models/authors)
  2. What the downloads actually are (pipeline groups)
  3. Repo author vs underlying-weights author (base_model attribution):
     who people pull from vs who made the weights
  4. Origin country of the underlying weights (hand-mapped, coverage shown)
  5. Vintage and staleness (created year, last-modified age)
  6. Model size (safetensors parameter counts, download-weighted)
  7. License and gating
  8. Hype vs use (likes census vs downloads census, log-log regression)
  9. Named-org catalogs (downloads vs catalog size, long-tail share)
 10. Supply firehose (2,000 newest repos: upload rate, labeling)

Outputs data/*.csv, charts/*.png, findings.json.
"""
import collections
import gzip
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW, DATA, CHARTS = ROOT / "data" / "raw", ROOT / "data", ROOT / "charts"
CHARTS.mkdir(exist_ok=True)
NOW = datetime(2026, 12, 17, tzinfo=timezone.utc)

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "font.family": "DejaVu Sans", "axes.edgecolor": "#cccccc",
    "axes.grid": True, "grid.color": "#eeeeee", "grid.linewidth": 0.7,
})
INK, ACCENT, ACCENT2, GREY = "#1a1a2e", "#c0392b", "#2471a3", "#95a5a6"


def load(name):
    with gzip.open(RAW / f"{name}.json.gz", "rt") as f:
        return json.load(f)


PIPELINE_GROUPS = {
    "sentence-similarity": "Embeddings & reranking",
    "feature-extraction": "Embeddings & reranking",
    "text-ranking": "Embeddings & reranking",
    "image-feature-extraction": "Embeddings & reranking",
    "text-generation": "LLM (text generation)",
    "image-text-to-text": "Multimodal LLM",
    "any-to-any": "Multimodal LLM",
    "image-to-text": "Multimodal LLM",
    "automatic-speech-recognition": "Speech & audio",
    "text-to-speech": "Speech & audio",
    "audio-to-audio": "Speech & audio",
    "audio-classification": "Speech & audio",
    "voice-activity-detection": "Speech & audio",
    "text-to-image": "Generative media",
    "image-to-video": "Generative media",
    "text-to-video": "Generative media",
    "image-text-to-video": "Generative media",
    "video-to-video": "Generative media",
    "image-to-3d": "Generative media",
    "text-to-3d": "Generative media",
    "image-to-image": "Generative media",
    "image-classification": "Vision (classic)",
    "zero-shot-image-classification": "Vision (classic)",
    "image-segmentation": "Vision (classic)",
    "object-detection": "Vision (classic)",
    "depth-estimation": "Vision (classic)",
    "fill-mask": "Legacy NLP",
    "token-classification": "Legacy NLP",
    "text-classification": "Legacy NLP",
    "translation": "Legacy NLP",
    "zero-shot-classification": "Legacy NLP",
    "question-answering": "Legacy NLP",
    "summarization": "Legacy NLP",
    "time-series-forecasting": "Time-series forecasting",
}

# Hand-mapped origin of the underlying weights, only where attribution is
# unambiguous. Anything not listed is "unclassified" and coverage is
# reported; no guessing for obscure accounts.
ORIGIN = {}
for a in ["Qwen", "BAAI", "MiniMaxAI", "deepseek-ai", "Wan-AI", "Alibaba-NLP",
          "zai-org", "moonshotai", "tencent", "openbmb", "stepfun-ai",
          "THUDM", "internlm", "01-ai", "Baichuan", "XiaomiMiMo", "Skywork",
          "inclusionAI", "ByteDance-Seed"]:
    ORIGIN[a] = "China"
for a in ["google", "google-bert", "google-t5", "openai", "openai-community",
          "facebook", "FacebookAI", "meta-llama", "microsoft", "nvidia",
          "autogluon", "argmaxinc", "amazon", "ibm-granite", "Snowflake",
          "apple", "allenai", "EleutherAI", "nomic-ai", "thinkingmachines",
          "intfloat", "distilbert", "HuggingFaceTB", "Qdrant"]:
    ORIGIN[a] = "United States"
for a in ["nreimers", "sentence-transformers", "cross-encoder", "mistralai",
          "Systran", "pyannote", "laion", "jinaai", "black-forest-labs",
          "stabilityai", "ISTA-DASLab", "ai-coustics"]:
    ORIGIN[a] = "Europe"
ORIGIN["Lightricks"] = "Israel"
ORIGIN["jonatasgrosman"] = "Brazil"
ORIGIN["timm"] = "Community (global)"

# Repo-author role: who runs the repo people actually pull from.
REPACKAGERS = {
    "unsloth", "Comfy-Org", "lmstudio-community", "AtomicChat", "mradermacher",
    "bartowski", "ggml-org", "Xenova", "huihui-ai", "DavidAU",
    "OpenUncensored", "HauhauCS", "mlx-community", "DeepBeepMeep",
    "TheBloke", "NousResearch", "audio-cpp",
}
LABS = {
    "Qwen", "BAAI", "deepseek-ai", "google", "openai", "facebook",
    "microsoft", "google-bert", "Alibaba-NLP", "nvidia", "FacebookAI",
    "google-t5", "ibm-granite", "amazon", "meta-llama", "zai-org",
    "Lightricks", "stabilityai", "MiniMaxAI", "mistralai", "openbmb",
    "Snowflake", "moonshotai", "tencent", "stepfun-ai", "apple", "allenai",
    "black-forest-labs", "HuggingFaceTB", "EleutherAI",
}
INFRA_RESEARCH = {
    "sentence-transformers", "autogluon", "argmaxinc", "cross-encoder",
    "intfloat", "Systran", "pyannote", "laion", "ISTA-DASLab", "distilbert",
    "nomic-ai", "Qdrant", "jinaai", "ai-coustics", "OpenMed",
}
COMMUNITY = {"timm", "jonatasgrosman", "hexgrad", "openai-community"}


def base_author(row):
    """Underlying-weights author from the base_model tag, else the author."""
    for t in row.get("tags") or []:
        m = re.match(r"base_model:([^:/]+)/", t)
        if m:
            return m.group(1), True
    return row.get("author") or row["id"].split("/")[0], False


def license_of(row):
    for t in row.get("tags") or []:
        if t.startswith("license:"):
            return t[8:]
    return "(none)"


def frame(rows):
    recs = []
    for r in rows:
        ba, is_deriv = base_author(r)
        tags = r.get("tags") or []
        recs.append({
            "id": r["id"],
            "author": r.get("author") or r["id"].split("/")[0],
            "base_author": ba, "is_derivative": is_deriv,
            "downloads": r["downloads"], "likes": r["likes"],
            "pipeline": r.get("pipeline_tag"),
            "group": PIPELINE_GROUPS.get(r.get("pipeline_tag"),
                                         "Other / unlabeled"),
            "license": license_of(r), "gated": bool(r.get("gated")),
            "gguf": "gguf" in tags,
            "params": (r.get("safetensors") or {}).get("total"),
            "created": r.get("createdAt"), "modified": r.get("lastModified"),
            "library": r.get("library_name"),
        })
    df = pd.DataFrame(recs)
    df["created_dt"] = pd.to_datetime(df["created"], utc=True)
    df["modified_dt"] = pd.to_datetime(df["modified"], utc=True)
    df["age_years"] = (NOW - df["created_dt"]).dt.days / 365.25
    df["stale_years"] = (NOW - df["modified_dt"]).dt.days / 365.25
    return df


def gini(x):
    x = np.sort(np.asarray(x, dtype=float))
    n = len(x)
    return (2 * np.arange(1, n + 1) @ x) / (n * x.sum()) - (n + 1) / n


def share(df, mask):
    return float(df.loc[mask, "downloads"].sum() / df["downloads"].sum())


def main():
    top = frame(load("top5000_downloads")).sort_values(
        "downloads", ascending=False).reset_index(drop=True)
    likes = frame(load("top1000_likes"))
    recent = frame(load("recent2000"))
    orgs = {k: frame(v) for k, v in load("org_catalogs").items()}
    total = top["downloads"].sum()
    F = {"snapshot": "2026-12-17", "top5000_downloads_per_month": int(total),
         "cutoff_downloads_rank5000": int(top["downloads"].iloc[-1])}

    # --- 1. concentration -------------------------------------------------
    for n in [1, 10, 100, 1000]:
        F[f"top{n}_share"] = float(top["downloads"].head(n).sum() / total)
    F["gini_top5000"] = float(gini(top["downloads"]))
    p = top["downloads"] / total
    F["effective_models"] = float(1 / (p ** 2).sum())
    auth = top.groupby("author")["downloads"].sum().sort_values(ascending=False)
    pa = auth / total
    F["n_authors_top5000"] = int(len(auth))
    F["effective_authors"] = float(1 / (pa ** 2).sum())
    F["top10_authors_share"] = float(auth.head(10).sum() / total)

    # --- 2. pipeline groups ----------------------------------------------
    grp = top.groupby("group")["downloads"].sum().sort_values(ascending=False)
    F["group_shares"] = {k: float(v / total) for k, v in grp.items()}
    F["top25_models"] = top.head(25)[["id", "downloads", "likes", "group"]] \
        .to_dict("records")

    # --- 3. repo author vs underlying weights ----------------------------
    base = top.groupby("base_author")["downloads"].sum() \
        .sort_values(ascending=False)
    F["repo_author_top15"] = {k: float(v / total)
                              for k, v in auth.head(15).items()}
    F["base_author_top15"] = {k: float(v / total)
                              for k, v in base.head(15).items()}
    F["derivative_share"] = share(top, top["is_derivative"])
    F["gguf_share"] = share(top, top["gguf"])
    F["derivative_model_share"] = float(top["is_derivative"].mean())
    role = top["author"].map(
        lambda a: "repackager" if a in REPACKAGERS else
        "lab" if a in LABS else
        "infra/research" if a in INFRA_RESEARCH else
        "community" if a in COMMUNITY else "unclassified")
    F["repo_role_shares"] = {
        k: float(v / total) for k, v in
        top.groupby(role)["downloads"].sum().items()}
    F["meta_llama_repo_share"] = float(auth.get("meta-llama", 0) / total)
    F["meta_llama_base_share"] = float(base.get("meta-llama", 0) / total)
    F["qwen_repo_share"] = float(auth.get("Qwen", 0) / total)
    F["qwen_base_share"] = float(base.get("Qwen", 0) / total)

    # --- 4. origin of underlying weights ---------------------------------
    top["origin"] = top["base_author"].map(ORIGIN).fillna("unclassified")
    F["origin_shares"] = {
        k: float(v / total) for k, v in
        top.groupby("origin")["downloads"].sum().items()}
    llm = top[top["group"].isin(["LLM (text generation)", "Multimodal LLM"])]
    F["origin_shares_llm_only"] = {
        k: float(v / llm["downloads"].sum()) for k, v in
        llm.groupby("origin")["downloads"].sum().items()}
    F["llm_downloads_per_month"] = int(llm["downloads"].sum())

    # --- 5. vintage / staleness ------------------------------------------
    F["created_year_shares"] = {
        str(k): float(v / total) for k, v in
        top.groupby(top["created_dt"].dt.year)["downloads"].sum().items()}
    F["pre2023_share"] = share(top, top["created_dt"].dt.year <= 2022)
    for yrs in [1, 2, 3]:
        F[f"not_modified_{yrs}y_share"] = share(top, top["stale_years"] > yrs)
    F["dl_weighted_median_age_years"] = float(np.average(
        top["age_years"], weights=top["downloads"]))

    # --- 6. size ----------------------------------------------------------
    sized = top[top["params"].notna() & (top["params"] > 0)]
    F["sized_download_coverage"] = float(sized["downloads"].sum() / total)
    sd = sized["downloads"].sum()
    for cap, label in [(1e8, "le_100m"), (5e8, "le_500m"), (1e9, "le_1b"),
                       (4e9, "le_4b"), (1e10, "le_10b")]:
        F[f"params_{label}_share_of_sized"] = float(
            sized.loc[sized["params"] <= cap, "downloads"].sum() / sd)
    srt = sized.sort_values("params")
    cum = np.cumsum(srt["downloads"]) / sd
    F["dl_weighted_median_params"] = float(
        srt["params"].iloc[np.searchsorted(cum, 0.5)])

    # --- 7. license / gating ---------------------------------------------
    lic = top.groupby("license")["downloads"].sum().sort_values(ascending=False)
    F["license_top8"] = {k: float(v / total) for k, v in lic.head(8).items()}
    permissive = {"apache-2.0", "mit", "bsd-3-clause", "bsd-2-clause", "isc",
                  "cc0-1.0", "unlicense", "mpl-2.0", "epl-2.0"}
    F["permissive_license_share"] = share(top, top["license"].isin(permissive))
    F["gated_share"] = share(top, top["gated"])
    F["gated_models_in_top5000"] = int(top["gated"].sum())

    # --- 8. hype vs use ---------------------------------------------------
    F["overlap_top1000_likes_downloads"] = int(
        len(set(likes["id"]) & set(top.head(1000)["id"])))
    F["median_downloads_top1000_liked"] = float(likes["downloads"].median())
    F["median_likes_top1000_downloaded"] = float(top.head(1000)["likes"].median())
    F["spearman_likes_downloads_top5000"] = float(
        top[["likes", "downloads"]].corr(method="spearman").iloc[0, 1])
    cand = top.head(500).copy()
    cand["dl_per_like"] = cand["downloads"] / cand["likes"].clip(lower=1)
    F["most_machine_pulled_top500"] = cand.nlargest(8, "dl_per_like")[
        ["id", "downloads", "likes", "dl_per_like"]].to_dict("records")
    F["most_human_loved_top500"] = cand.nsmallest(8, "dl_per_like")[
        ["id", "downloads", "likes", "dl_per_like"]].to_dict("records")

    # OLS: log10 downloads on hype, age, gating, derivative, license, group
    d = top.copy()
    d["y"] = np.log10(d["downloads"])
    d["log_likes"] = np.log10(d["likes"] + 1)
    d["permissive"] = d["license"].isin(permissive).astype(float)
    dummies = pd.get_dummies(d["group"], drop_first=True, dtype=float)
    X = pd.concat([pd.Series(1.0, index=d.index, name="const"),
                   d[["log_likes", "age_years", "stale_years"]],
                   d[["gated", "is_derivative", "gguf", "permissive"]]
                   .astype(float), dummies], axis=1)
    beta, *_ = np.linalg.lstsq(X.values, d["y"].values, rcond=None)
    resid = d["y"].values - X.values @ beta
    dof = len(d) - X.shape[1]
    cov = np.linalg.inv(X.values.T @ X.values) * (resid @ resid / dof)
    se = np.sqrt(np.diag(cov))
    F["ols_r2"] = float(1 - (resid @ resid) /
                        ((d["y"] - d["y"].mean()) ** 2).sum())
    F["ols_coefs"] = {c: {"coef": float(b), "se": float(s)}
                      for c, b, s in zip(X.columns, beta, se)}

    # --- 9. org catalogs --------------------------------------------------
    org_rows = []
    for org, odf in orgs.items():
        if len(odf) == 0:
            continue
        org_rows.append({
            "org": org, "models": len(odf),
            "downloads_per_month": int(odf["downloads"].sum()),
            "median_downloads": float(odf["downloads"].median()),
            "share_under_100": float((odf["downloads"] < 100).mean()),
            "gated_share_models": float(odf["gated"].mean()),
            "top_model": odf.loc[odf["downloads"].idxmax(), "id"],
            "top_model_downloads": int(odf["downloads"].max()),
        })
    org_df = pd.DataFrame(org_rows).sort_values(
        "downloads_per_month", ascending=False)
    org_df.to_csv(DATA / "org_catalogs.csv", index=False)
    F["org_catalogs"] = org_rows

    # --- 10. supply firehose ---------------------------------------------
    span_h = (recent["created_dt"].max() - recent["created_dt"].min()) \
        .total_seconds() / 3600
    F["recent2000_span_hours"] = float(span_h)
    F["uploads_per_day_implied"] = float(2000 / span_h * 24)
    F["recent_unique_authors"] = int(recent["author"].nunique())
    F["recent_with_pipeline_share"] = float(recent["pipeline"].notna().mean())
    F["recent_with_license_share"] = float(
        (recent["license"] != "(none)").mean())
    F["recent_top_author"] = recent["author"].value_counts().head(3).to_dict()

    top.drop(columns=["created_dt", "modified_dt"]).to_csv(
        DATA / "top5000_models.csv", index=False)
    with open(ROOT / "findings.json", "w") as f:
        json.dump(F, f, indent=1, default=str)

    make_charts(top, grp, auth, base, org_df, F)
    print(json.dumps({k: v for k, v in F.items()
                      if k not in ("top25_models", "org_catalogs",
                                   "ols_coefs")}, indent=1, default=str))
    print("OLS R2", round(F["ols_r2"], 3))
    for k, v in F["ols_coefs"].items():
        print(f"  {k}: {v['coef']:+.3f} (se {v['se']:.3f})")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(CHARTS / name, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("chart", name)


def make_charts(top, grp, auth, base, org_df, F):
    total = top["downloads"].sum()
    # 1 pipeline groups
    g = grp.sort_values()
    fig, ax = plt.subplots(figsize=(9, 5.2))
    colors = [ACCENT if k in ("LLM (text generation)", "Multimodal LLM")
              else ACCENT2 for k in g.index]
    ax.barh(g.index, g.values / total * 100, color=colors)
    for i, v in enumerate(g.values / total * 100):
        ax.text(v + 0.3, i, f"{v:.1f}%", va="center", fontsize=9)
    ax.set_xlabel("Share of top-5,000 model downloads, % per month")
    ax.set_title("Open AI is mostly plumbing\n(red = the chatbot part)",
                 loc="left", fontsize=13, color=INK)
    ax.set_xlim(0, max(g.values / total * 100) * 1.18)
    save(fig, "01_pipeline_groups.png")

    # 2 repo vs underlying
    names = list(base.head(12).index)
    y = np.arange(len(names))[::-1]
    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.barh(y + 0.2, [auth.get(n, 0) / total * 100 for n in names],
            height=0.38, color=GREY, label="Pulled from their repo")
    ax.barh(y - 0.2, [base[n] / total * 100 for n in names],
            height=0.38, color=ACCENT, label="Their weights, incl. repacks")
    ax.set_yticks(y, names)
    ax.set_xlabel("Share of top-5,000 downloads, %")
    ax.set_title("Qwen made the weights. Middlemen run the shelves.",
                 loc="left", fontsize=13, color=INK)
    ax.legend(frameon=False, fontsize=9)
    save(fig, "02_repo_vs_weights.png")

    # 3 concentration curve
    cum = np.cumsum(top["downloads"]) / total * 100
    fig, ax = plt.subplots(figsize=(8.5, 5))
    ax.plot(np.arange(1, len(cum) + 1), cum, color=ACCENT2, lw=2)
    ax.set_xscale("log")
    for n in [10, 100, 1000]:
        ax.scatter([n], [cum[n - 1]], color=ACCENT, zorder=5)
        ax.annotate(f"top {n}: {cum[n-1]:.0f}%", (n, cum[n - 1]),
                    textcoords="offset points", xytext=(8, -12), fontsize=10)
    ax.set_xlabel("Models ranked by downloads (log scale)")
    ax.set_ylabel("Cumulative share of downloads, %")
    ax.set_title("2.76B downloads a month, and the head eats first",
                 loc="left", fontsize=13, color=INK)
    save(fig, "03_concentration.png")

    # 4 vintage + staleness
    yr = top.groupby(top["created_dt"].dt.year)["downloads"].sum() / total * 100
    stale_bins = pd.cut(top["stale_years"], [-0.01, 0.25, 1, 2, 3, 10],
                        labels=["<3mo", "3mo-1y", "1-2y", "2-3y", "3y+"])
    st = top.groupby(stale_bins, observed=True)["downloads"].sum() / total * 100
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.6))
    axes[0].bar(yr.index.astype(str), yr.values, color=ACCENT2)
    axes[0].set_title("Downloads by repo creation year", loc="left", fontsize=11)
    axes[0].set_ylabel("% of downloads")
    axes[1].bar(st.index.astype(str), st.values, color=ACCENT)
    axes[1].set_title("Downloads by time since last update", loc="left",
                      fontsize=11)
    fig.suptitle("A fifth of demand runs on pre-ChatGPT repos",
                 x=0.02, ha="left", fontsize=13, color=INK)
    save(fig, "04_vintage.png")

    # 5 likes vs downloads
    fig, ax = plt.subplots(figsize=(8.5, 5.4))
    for name, sub in top.groupby("group"):
        ax.scatter(sub["likes"] + 1, sub["downloads"], s=7, alpha=0.45,
                   label=name)
    for _, r in top.head(3).iterrows():
        ax.annotate(r["id"], (r["likes"] + 1, r["downloads"]), fontsize=8,
                    xytext=(6, 6), textcoords="offset points")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("Likes (humans approving)")
    ax.set_ylabel("Downloads per month (machines pulling)")
    ax.set_title("Hype and use are different economies",
                 loc="left", fontsize=13, color=INK)
    ax.legend(fontsize=7.5, frameon=False, loc="lower right")
    save(fig, "05_hype_vs_use.png")

    # 6 org catalogs scatter
    fig, ax = plt.subplots(figsize=(8.5, 5.4))
    ax.scatter(org_df["models"], org_df["downloads_per_month"] / 1e6,
               s=45, color=ACCENT2, alpha=0.8)
    for _, r in org_df.iterrows():
        if r["org"] in ("Qwen", "meta-llama", "sentence-transformers",
                        "unsloth", "Comfy-Org", "autogluon", "BAAI",
                        "mlx-community", "facebook", "google", "mistralai",
                        "argmaxinc"):
            ax.annotate(r["org"], (r["models"], r["downloads_per_month"] / 1e6),
                        fontsize=8.5, xytext=(5, 5),
                        textcoords="offset points")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("Models in catalog (log)")
    ax.set_ylabel("Downloads per month, millions (log)")
    ax.set_title("Catalog size is not demand", loc="left", fontsize=13,
                 color=INK)
    save(fig, "06_org_catalogs.png")

    # 7 size buckets
    sized = top[top["params"].notna() & (top["params"] > 0)].copy()
    bins = [0, 1e8, 5e8, 1e9, 4e9, 1e10, 7e10, np.inf]
    labels = ["<100M", "100-500M", "0.5-1B", "1-4B", "4-10B", "10-70B", "70B+"]
    sized["bucket"] = pd.cut(sized["params"], bins, labels=labels)
    b = sized.groupby("bucket", observed=True)["downloads"].sum()
    b = b / b.sum() * 100
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.bar(b.index.astype(str), b.values, color=ACCENT2)
    for i, v in enumerate(b.values):
        ax.text(i, v + 0.7, f"{v:.0f}%", ha="center", fontsize=9)
    ax.set_ylabel("% of sized downloads")
    ax.set_xlabel("Parameters")
    ax.set_title("The median downloaded model is 137M parameters",
                 loc="left", fontsize=13, color=INK)
    save(fig, "07_model_size.png")


if __name__ == "__main__":
    main()
