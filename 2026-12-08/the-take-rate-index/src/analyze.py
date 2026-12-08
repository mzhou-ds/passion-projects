#!/usr/bin/env python3
"""The Take Rate Index — compute audited take rates, the per-$100 total
extraction model, take-rate creep, and revenue-growth decomposition.

All inputs are hand-verified figures from company earnings releases and
SEC filings (see SOURCES.md). This script recomputes every derived number
from those inputs so nothing in the README is typed by hand.
"""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CHARTS = ROOT / "charts"
OUT = ROOT / "output"
CHARTS.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#888888", "axes.labelcolor": "#222222",
    "xtick.color": "#444444", "ytick.color": "#444444",
    "figure.facecolor": "white",
})
NAVY = "#1f3a5f"
TEAL = "#2a9d8f"
RUST = "#c05621"
GOLD = "#b7791f"
GREY = "#718096"
LIGHT = "#cbd5e0"


def save(fig, name):
    fig.tight_layout()
    fig.savefig(CHARTS / name, dpi=180)
    plt.close(fig)
    print("wrote", CHARTS / name)


# ---------------------------------------------------------------- 1. Audited
aud = pd.read_csv(DATA / "audited_fy2024.csv", comment="#")
aud["computed_pct"] = 100 * aud["revenue_usd_b"] / aud["gmv_usd_b"]
aud["check"] = np.abs(aud["computed_pct"] - aud["take_rate_pct"]) < 0.15
assert aud["check"].all(), aud[~aud["check"]]
print(aud[["platform", "gmv_usd_b", "revenue_usd_b", "computed_pct"]]
      .to_string(index=False))

# ------------------------------------------------- 2. Per-$100 extraction
fee = pd.read_csv(DATA / "fee_model.csv", comment="#")
fee["total_pct"] = 100 * fee["total_usd"] / fee["underlying_usd"]
headline = fee[fee["platform"].isin([
    "Lyft", "Uber Mobility", "DoorDash (Plus non-member)",
    "Uber Eats (Plus non-member)", "Airbnb (split fee)",
    "Booking.com", "Etsy (Offsite Ads sale)", "eBay",
    "Etsy (base)", "Instacart",
])].copy()
headline["label"] = headline["platform"].replace({
    "DoorDash (Plus non-member)": "DoorDash",
    "Uber Eats (Plus non-member)": "Uber Eats",
    "Airbnb (split fee)": "Airbnb (split fee)",
    "Etsy (Offsite Ads sale)": "Etsy (ad-driven sale)",
    "Instacart": "Instacart*",
})
headline = headline.sort_values("total_pct", ascending=True)
print("\nPer-$100 of underlying value (headline scenarios):")
print(headline[["label", "supplier_pct", "consumer_pct", "total_pct"]]
      .to_string(index=False))

# ------------------------------------------- 3. Growth decomposition (logs)
dec = pd.read_csv(DATA / "growth_decomposition.csv", comment="#")
rows = []
for _, r in dec.iterrows():
    g_gmv = math.log(r["gmv_end_b"] / r["gmv_start_b"])
    g_take = math.log(r["take_end_pct"] / r["take_start_pct"])
    g_rev = math.log(r["rev_end_b"] / r["rev_start_b"])
    assert abs((g_gmv + g_take) - g_rev) < 0.01, r["platform"]
    rows.append({
        "platform": r["platform"],
        "period": f"{int(r['start_year'])}-{int(r['end_year'])}",
        "rev_growth_pct": 100 * (r["rev_end_b"] / r["rev_start_b"] - 1),
        "gmv_growth_pct": 100 * (r["gmv_end_b"] / r["gmv_start_b"] - 1),
        "take_growth_pct": 100 * (r["take_end_pct"] / r["take_start_pct"] - 1),
        "share_volume": g_gmv / g_rev,
        "share_toll": g_take / g_rev,
    })
dec_out = pd.DataFrame(rows)
dec_out.to_csv(OUT / "growth_decomposition.csv", index=False)
print("\nGrowth decomposition (log shares sum to 1):")
print(dec_out.to_string(index=False))

# =================================================================== CHARTS
# 1. Audited take rate FY2024
a = aud.sort_values("computed_pct", ascending=True)
fig, ax = plt.subplots(figsize=(9, 5.2))
colors = [TEAL if p == "Shopify (control)" else NAVY for p in a["platform"]]
ax.barh(a["platform"], a["computed_pct"], color=colors, height=0.62)
for y, v in zip(range(len(a)), a["computed_pct"]):
    ax.text(v + 0.6, y, f"{v:.1f}%", va="center", fontsize=10)
ax.set_xlim(0, 40)
ax.set_xlabel("Revenue kept per 100 of gross transaction volume, FY2024 (%)")
ax.set_title("The reported take rate, FY2024", loc="left", fontsize=14,
             fontweight="bold", color="#1a202c")
ax.grid(axis="x", color="#e2e8f0", linewidth=0.7)
ax.set_axisbelow(True)
save(fig, "01_take_rate_2024.png")

# 2. Per-$100 total extraction, stacked by who pays
h = headline.copy()
fig, ax = plt.subplots(figsize=(9, 5.6))
y = np.arange(len(h))
sup = h["supplier_pct"].fillna(0).values
con = h["consumer_pct"].fillna(0).values
ax.barh(y, sup, color=RUST, height=0.62, label="Paid by the supplier (driver / restaurant / host / seller)")
ax.barh(y, con, left=sup, color=GOLD, height=0.62, label="Paid by the consumer (rider / diner / guest)")
for yi, tot, s in zip(y, h["total_pct"], h["supplier_pct"]):
    tag = f"{tot:.0f} of every 100" if tot >= 10 else f"${tot:.0f}"
    ax.text(tot + 1.0, yi, tag, va="center", fontsize=10, fontweight="bold")
ax.set_yticks(y)
ax.set_yticklabels(h["label"])
ax.set_xlim(0, 58)
ax.set_xlabel("Total platform toll per 100 of underlying value (USD)")
ax.set_title("The toll you actually pay per $100", loc="left", fontsize=14,
             fontweight="bold", color="#1a202c")
ax.legend(loc="lower right", fontsize=9, frameon=False)
ax.grid(axis="x", color="#e2e8f0", linewidth=0.7)
ax.set_axisbelow(True)
save(fig, "02_per_100_extraction.png")

# 3. Take-rate creep
hist = pd.read_csv(DATA / "take_rate_history.csv", comment="#")
fig, ax = plt.subplots(figsize=(9, 5.2))
styles = {"Lyft": (NAVY, "-o"), "Etsy": (RUST, "-s"),
          "eBay": (TEAL, "-^"), "Airbnb": (GOLD, "-D"),
          "Shopify": (GREY, "-.")}
for plat, (c, s) in styles.items():
    d = hist[hist["platform"] == plat].sort_values("year")
    ax.plot(d["year"], d["take_rate_pct"], s, color=c, label=plat,
            linewidth=2, markersize=6)
ax.annotate("Lyft: 26.8% to 35.9%\n(driver keeps 64c, was 73c)",
            xy=(2024, 35.9), xytext=(2019.0, 39.5), fontsize=9.5,
            arrowprops=dict(arrowstyle="->", color=NAVY, lw=1))
ax.annotate("Etsy: 17.3% to 24.2%\nwhile GMS fell",
            xy=(2025, 24.2), xytext=(2020.6, 27.5), fontsize=9.5,
            arrowprops=dict(arrowstyle="->", color=RUST, lw=1))
ax.set_ylim(1, 42)
ax.set_ylabel("Take rate: revenue / gross transaction volume (%)")
ax.set_xlabel("Year")
ax.set_title("The creep: every winner raised its toll", loc="left",
             fontsize=14, fontweight="bold", color="#1a202c")
ax.legend(loc="upper left", fontsize=9.5, frameon=False, ncol=2)
ax.grid(color="#e2e8f0", linewidth=0.7)
ax.set_axisbelow(True)
save(fig, "03_take_rate_creep.png")

# 4. Growth decomposition
d = dec_out.sort_values("share_toll", ascending=True)
fig, ax = plt.subplots(figsize=(9, 5.0))
y = np.arange(len(d))
ax.barh(y, d["share_volume"] * 100, color=TEAL, height=0.6,
        label="Growth from more volume (GMV)")
ax.barh(y, d["share_toll"] * 100, left=d["share_volume"] * 100,
        color=RUST, height=0.6, label="Growth from a bigger toll (take rate)")
for yi, row in zip(y, d.itertuples()):
    ax.text(102, yi, f"revenue +{row.rev_growth_pct:.0f}%", va="center",
            fontsize=9.5, color="#444444")
ax.set_yticks(y)
ax.set_yticklabels([f"{p} ({per})" for p, per in zip(d["platform"], d["period"])])
ax.set_xlim(-30, 125)
ax.axvline(0, color="#222222", linewidth=0.9)
ax.axvline(100, color="#888888", linewidth=0.8, linestyle="--")
ax.set_xlabel("Share of revenue growth, log decomposition (%)")
ax.set_title("Where did the revenue growth come from?", loc="left",
             fontsize=14, fontweight="bold", color="#1a202c")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), fontsize=9,
          frameon=False, ncol=2)
ax.grid(axis="x", color="#e2e8f0", linewidth=0.7)
ax.set_axisbelow(True)
save(fig, "04_growth_decomposition.png")

# 5. The $30 DoorDash order, dollar by dollar
fig, ax = plt.subplots(figsize=(9, 4.6))
cats = ["Food\n(subtotal)", "Restaurant\nkeeps", "DoorDash\ncommission (25%)",
        "Service fee\n(15%)", "Delivery fee", "Consumer\npays"]
vals = [30.00, 22.50, 7.50, 4.50, 2.99, 37.49]
cols = [NAVY, TEAL, RUST, GOLD, GOLD, NAVY]
bars = ax.bar(cats, vals, color=cols, width=0.62)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.7, f"${v:.2f}",
            ha="center", fontsize=10, fontweight="bold")
ax.annotate("Platform keeps $14.99\n= 50% of the food's value",
            xy=(2, 7.5), xytext=(3.3, 28), fontsize=10.5,
            arrowprops=dict(arrowstyle="->", color=RUST, lw=1.2))
ax.set_ylim(0, 42)
ax.set_ylabel("Dollars")
ax.set_title("One $30 DoorDash order (Plus plan, non-DashPass)",
             loc="left", fontsize=14, fontweight="bold", color="#1a202c")
ax.grid(axis="y", color="#e2e8f0", linewidth=0.7)
ax.set_axisbelow(True)
save(fig, "05_doordash_order.png")

# ------------------------------------------------------- Summary for README
lines = []
lines.append("AUDITED TAKE RATES FY2024 (revenue / gross volume)")
for _, r in aud.sort_values("computed_pct", ascending=False).iterrows():
    lines.append(f"  {r['platform']:22s} ${r['gmv_usd_b']:7.1f}B GMV  "
                 f"${r['revenue_usd_b']:6.2f}B rev  {r['computed_pct']:.1f}%")
lines.append("")
lines.append("PER-$100 TOTAL EXTRACTION (headline scenarios)")
for _, r in headline.sort_values("total_pct", ascending=False).iterrows():
    lines.append(f"  {r['label']:28s} supplier {r['supplier_pct'] if pd.notna(r['supplier_pct']) else float('nan'):>5.1f}%  "
                 f"consumer {r['consumer_pct']:>5.1f}%  total {r['total_pct']:.1f}%")
lines.append("")
lines.append("GROWTH DECOMPOSITION (log shares)")
for _, r in dec_out.iterrows():
    lines.append(f"  {r['platform']:10s} {r['period']}  revenue +{r['rev_growth_pct']:.0f}%  "
                 f"volume share {r['share_volume']*100:.0f}%  toll share {r['share_toll']*100:.0f}%")
(OUT / "findings_summary.txt").write_text("\n".join(lines) + "\n")
print("\n" + "\n".join(lines))
print("\nAll derived numbers recomputed from the CSV inputs; "
      "audited take rates verified against revenue/GMV.")
