"""Charts for build #110. Reads data/*.csv + summary.json, writes charts/*.png."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon as MplPolygon

ROOT = Path(__file__).resolve().parent.parent
DATA, CHARTS, RAW = ROOT / "data", ROOT / "charts", ROOT / "data" / "raw"
CHARTS.mkdir(exist_ok=True)
summary = json.loads((DATA / "summary.json").read_text())
county = pd.read_csv(DATA / "county_stats.csv", dtype={"fips": str})
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.dpi": 150})
NAVY, RUST, TEAL, GREY = "#1f3a5f", "#c0502e", "#2e7d6b", "#8a8a8a"

# ------------------------------------------------------------------ 1. hubs
hubs = pd.read_csv(DATA / "hubs.csv").head(10).iloc[::-1]
fig, ax = plt.subplots(figsize=(9, 5.2))
y = np.arange(len(hubs))
ax.barh(y - 0.2, hubs.top20_counties, height=0.4, color=GREY, label="in county's top 20")
ax.barh(y + 0.2, hubs.top10_counties, height=0.4, color=NAVY, label="in county's top 10")
ax.barh(y + 0.2, hubs.top5_counties, height=0.4, color=RUST, label="in county's top 5")
for yi, (_, r) in zip(y, hubs.iterrows()):
    ax.text(r.top20_counties + 25, yi - 0.2, f"{int(r.top20_counties):,}", va="center", fontsize=9)
    ax.text(r.top10_counties + 25, yi + 0.2, f"{int(r.top10_counties):,}", va="center", fontsize=9)
ax.set_yticks(y, [f"{n} ({p/1e6:.1f}M)" for n, p in zip(hubs.name, hubs["pop"])])
ax.set_xlabel("Number of US counties (of 3,119) listing this county among their top friend destinations")
ax.set_title("Phoenix is America's broadest friendship hub\nMaricopa is a top-20 friend destination for 46% of counties",
             loc="left", fontsize=12, weight="bold")
ax.legend(frameon=False, loc="lower right")
ax.set_xlim(0, 1650)
fig.tight_layout(); fig.savefig(CHARTS / "hub_breadth.png"); plt.close(fig)

# ------------------------------------------------------------------ maps helper
geo = json.loads((RAW / "counties.geojson").read_text())
def draw_map(ax, values, cmap, vmin=None, vmax=None, categorical=False):
    patches, cols = [], []
    for feat in geo["features"]:
        fips = feat["properties"]["STATE"] + feat["properties"]["COUNTY"]
        if fips not in values or pd.isna(values[fips]):
            continue
        geom = feat["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for poly in polys:
            ring = np.array(poly[0], dtype=float)
            if len(ring) < 3:
                continue
            patches.append(MplPolygon(ring, closed=True))
            cols.append(values[fips])
    pc = PatchCollection(patches, cmap=cmap, linewidths=0.05, edgecolors="white")
    pc.set_array(np.array(cols, dtype=float))
    if vmin is not None:
        pc.set_clim(vmin, vmax)
    ax.add_collection(pc)
    ax.set_xlim(-125, -66); ax.set_ylim(24, 50)
    ax.set_aspect(1.25); ax.axis("off")
    return pc

# ------------------------------------------------------------------ 2. radius map
fig, ax = plt.subplots(figsize=(10, 5.6))
vals = dict(zip(county.fips, county.over500 * 100))
pc = draw_map(ax, vals, "YlOrRd", 0, 65)
cb = fig.colorbar(pc, ax=ax, shrink=0.75, pad=0.01)
cb.set_label("% of a county's Facebook friends living 500+ miles away")
ax.set_title("The friendship radius map: the Mountain West and Florida import their friends;\n"
             "Appalachia, the Rio Grande Valley and Cajun Louisiana keep theirs home",
             loc="left", fontsize=12, weight="bold")
fig.tight_layout(); fig.savefig(CHARTS / "radius_map.png"); plt.close(fig)

# ------------------------------------------------------------------ 3. regions map
fig, ax = plt.subplots(figsize=(10, 5.6))
import matplotlib.colors as mcolors
vals = {f: (mcolors.hsv_to_rgb(((r * 0.6180339887) % 1.0, 0.5, 0.88)) if r >= 0 else (0.9, 0.9, 0.9))
        for f, r in zip(county.fips, county.friendship_region)}
# draw_map colours by scalar; do categorical manually via scalar = hue and hsv cmap
vals = {f: ((r * 0.6180339887) % 1.0 if r >= 0 else np.nan)
        for f, r in zip(county.fips, county.friendship_region)}
draw_map(ax, vals, "hsv", 0, 1)
ax.set_title(f"America's {summary['n_friendship_regions']} friendship regions "
             "(Louvain communities on the county friendship graph)\n"
             "California splits in two; Phoenix and Las Vegas belong to Southern California's region",
             loc="left", fontsize=12, weight="bold")
fig.tight_layout(); fig.savefig(CHARTS / "friendship_regions_map.png"); plt.close(fig)

# ------------------------------------------------------------------ 4. decay + border
decay = pd.DataFrame(summary["distance_decay"])
border = pd.DataFrame(summary["border_tax_by_band"])
fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
mid = np.sqrt(decay.lo.clip(lower=5) * decay.hi)
axes[0].plot(mid, decay.median_sci, marker="o", color=NAVY)
axes[0].set_xscale("log"); axes[0].set_yscale("log")
axes[0].set_xlabel("County centroid distance (miles, log scale)")
axes[0].set_ylabel("Median SCI (relative friendship probability, log scale)")
axes[0].set_title("Friendship decays fast, then floors:\nmedian pair at 25 mi is ~2,300x likelier\nto be friends than at 1,000 mi", loc="left", fontsize=11, weight="bold")
axes[0].grid(alpha=0.25)
labels = [f"{lo}-{hi}" for lo, hi in zip(border.lo, border.hi)]
axes[1].bar(labels, border.same_state_multiplier, color=[RUST] + [NAVY] * 4)
for i, v in enumerate(border.same_state_multiplier):
    axes[1].text(i, v + 0.15, f"{v:.1f}x", ha="center", fontsize=10)
axes[1].set_xlabel("Distance band (miles)")
axes[1].set_ylabel("Same-state friendship multiplier\n(at the same distance)")
axes[1].set_title("The state-line tax: crossing into another\nstate cuts friendship probability ~2.6x\nfor neighbouring counties", loc="left", fontsize=11, weight="bold")
axes[1].grid(axis="y", alpha=0.25)
fig.tight_layout(); fig.savefig(CHARTS / "decay_and_border_tax.png"); plt.close(fig)

# ------------------------------------------------------------------ 5. radius model scatter
sub = county.dropna(subset=["resid_over500"]).copy()
fig, ax = plt.subplots(figsize=(9, 5.6))
sc = ax.scatter(sub.exp_over500 * 100, sub.over500 * 100, c=sub.resid_over500 * 100,
                cmap="RdBu_r", vmin=-18, vmax=18, s=np.sqrt(sub["pop"]) / 28,
                alpha=0.65, linewidths=0)
lims = [55, 100]
ax.plot(lims, lims, color=GREY, ls="--", lw=1)
ax.text(96, 97.5, "friends drawn\nat random by\npopulation", fontsize=8, color=GREY, ha="right")
label = ["Summit County", "Geary County", "Teton County", "El Paso County", "Monroe County",
         "Denver County", "Webb County", "Middlesex County", "Santa Clara County",
         "San Francisco County", "Maricopa County", "Cook County"]
for _, r in sub[sub.name.isin(label)].iterrows():
    ax.annotate(f"{r['name'].replace(' County','')}, {r.state}",
                (r.exp_over500 * 100, r.over500 * 100), fontsize=8,
                xytext=(4, 4), textcoords="offset points")
ax.set_xlabel("% of Americans living 500+ miles away (geography of opportunity)")
ax.set_ylabel("% of county's friends living 500+ miles away")
ax.set_title("Every county is more local than random. Ski towns, bases and retiree\n"
             "coasts are the least local; colour = long-distance share unexplained by the model",
             loc="left", fontsize=12, weight="bold")
cb = fig.colorbar(sc, ax=ax, shrink=0.85)
cb.set_label("Residual (percentage points)")
fig.tight_layout(); fig.savefig(CHARTS / "radius_model.png"); plt.close(fig)

# ------------------------------------------------------------------ 6. states
states = pd.read_csv(DATA / "state_stats.csv").sort_values("instate_share")
fig, ax = plt.subplots(figsize=(9, 7))
colors = [RUST if s in ["NV", "CO", "DC"] else NAVY if s in ["MI", "OH", "LA"] else GREY
          for s in states.state]
ax.barh(states.state, states.instate_share * 100, color=colors)
ax.set_xlabel("% of residents' Facebook friends who live in the same state")
ax.set_title("Michigan keeps its friends. Nevada's live in California.\n"
             "(Nevada: 37% in-state, 19% in California alone; DC excluded from the story at 13%)",
             loc="left", fontsize=12, weight="bold")
ax.tick_params(axis="y", labelsize=8)
fig.tight_layout(); fig.savefig(CHARTS / "state_insularity.png"); plt.close(fig)

# ------------------------------------------------------------------ 7. Canada border
pairs = summary["canada_border_pairs"]
rows = [
    ("Alberta – British Columbia", pairs["Alberta-British Columbia"], "within Canada"),
    ("Alberta – Saskatchewan", pairs["Alberta-Saskatchewan"], "within Canada"),
    ("Alberta – Montana", pairs["Alberta-Montana"], "cross-border"),
    ("BC – Washington", pairs["BC-Washington"], "cross-border"),
    ("Ontario – Manitoba", pairs["Ontario-Manitoba"], "within Canada"),
    ("Ontario – Quebec", pairs["Ontario-Quebec"], "within Canada"),
    ("Ontario – New York", pairs["Ontario-New York"], "cross-border"),
    ("Quebec – Vermont", pairs["Quebec-Vermont"], "cross-border"),
    ("Manitoba – North Dakota", pairs["Manitoba-North Dakota"], "cross-border"),
    ("Saskatchewan – North Dakota", pairs["Saskatchewan-North Dakota"], "cross-border"),
    ("New Brunswick – Nova Scotia", pairs["New Brunswick-Nova Scotia"], "within Canada"),
    ("New Brunswick – Maine", pairs["New Brunswick-Maine"], "cross-border"),
]
rows.sort(key=lambda r: r[1])
fig, ax = plt.subplots(figsize=(9, 5.4))
ax.barh([r[0] for r in rows], [r[1] for r in rows],
        color=[RUST if r[2] == "cross-border" else NAVY for r in rows])
ax.set_xscale("log")
ax.set_xlabel("SCI between adjacent provinces/states (relative friendship probability, log scale)")
ax.set_title("The international border tax dwarfs the state-line tax\n"
             "An Albertan is ~16x likelier to friend a British Columbian than a Montanan",
             loc="left", fontsize=12, weight="bold")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=NAVY, label="adjacent, within Canada"),
                   Patch(color=RUST, label="adjacent, cross-border")], frameon=False, loc="lower right")
fig.tight_layout(); fig.savefig(CHARTS / "canada_border_tax.png"); plt.close(fig)

print("charts:", sorted(p.name for p in CHARTS.glob("*.png")))
