"""Charts for the attempt-selection build. Reads data/*.csv from 02_analysis.py."""
import json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA, CHARTS = ROOT / "data", ROOT / "charts"
CHARTS.mkdir(exist_ok=True)
COLORS = {"Squat": "#2563eb", "Bench": "#dc2626", "Deadlift": "#059669"}
plt.rcParams.update({"figure.dpi": 150, "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(CHARTS / name)
    plt.close(fig)
    print(name)


# 1. success by attempt
df = pd.read_csv(DATA / "success_by_attempt.csv")
fig, ax = plt.subplots(figsize=(7, 4.2))
for lift, g in df.groupby("lift"):
    ax.plot(g.attempt, g.success_pct, marker="o", lw=2.5, color=COLORS[lift], label=lift)
    for _, r in g.iterrows():
        ax.annotate(f"{r.success_pct:.0f}%", (r.attempt, r.success_pct),
                    textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9)
ax.set_xticks([1, 2, 3]); ax.set_xticklabels(["Opener", "Second", "Third"])
ax.set_ylim(35, 102); ax.set_ylabel("Attempts made (%)")
ax.set_title("The third bench is a coin flip\n1.13M raw full-power entries, 2010-2026")
ax.legend(frameon=False); ax.grid(axis="y", alpha=0.25)
save(fig, "success_by_attempt.png")

# 2. jump size: success flat, expected kilos rising
df = pd.read_csv(DATA / "third_attempt_jump_ev.csv")
labels = ["0-1.5", "1.5-2.5", "2.5-3.5", "3.5-4.5", "4.5-5.5", "5.5-7", "7-9", "9-12", "12+"]
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharex=True)
for lift, g in df.groupby("lift"):
    x = range(len(g))
    axes[0].plot(x, g.success_pct, marker="o", lw=2.5, color=COLORS[lift], label=lift)
    axes[1].plot(x, g.expected_gain_kg, marker="o", lw=2.5, color=COLORS[lift], label=lift)
axes[0].set_title("Bigger jump, barely lower make rate")
axes[0].set_ylabel("Third attempts made (%)")
axes[1].set_title("So expected kilos keep rising with the jump")
axes[1].set_ylabel("Expected gain over best-so-far (kg)")
for ax in axes:
    ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels, rotation=40, ha="right")
    ax.set_xlabel("Third-attempt jump over best-so-far (%)")
    ax.grid(axis="y", alpha=0.25); ax.legend(frameon=False)
save(fig, "jump_ev.png")

# 3. retake paradox
df = pd.read_csv(DATA / "retake_after_miss.csv")
df = df[df.transition == "2->3"]
fig, ax = plt.subplots(figsize=(7.5, 4.2))
cats = ["Retake\nsame weight", "Add\n2.5 kg", "Add\n5 kg", "Add\n>5 kg"]
x = range(len(cats)); w = 0.25
for i, (lift, g) in enumerate(df.groupby("lift")):
    vals = g.success_pct.tolist()
    bars = ax.bar([v + (i - 1) * w for v in x], vals, width=w,
                  color=COLORS[lift], label=lift)
    for b, v in zip(bars, vals):
        ax.annotate(f"{v:.0f}", (b.get_x() + b.get_width() / 2, v),
                    xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8)
ax.set_xticks(list(x)); ax.set_xticklabels(cats)
ax.set_ylabel("Third attempt made after missing the second (%)")
ax.set_title("After a miss, adding weight beats retaking it\n(the attempt sheet reveals what the lifter knows)")
ax.legend(frameon=False); ax.grid(axis="y", alpha=0.25); ax.set_ylim(0, 78)
save(fig, "retake_paradox.png")

# 4. tournament: situation success + excess bunching
sit = pd.read_csv(DATA / "tournament_situation.csv")
order = ["already_ahead", "place_within_10kg", "place_10_20kg", "hopeless_over_20kg"]
names = ["Already\nahead", "Place within\n10 kg", "Place\n10-20 kg away", "Hopeless\n(>20 kg back)"]
sit = sit.set_index("situation").loc[order]
exc = pd.read_csv(DATA / "tournament_excess.csv")
exc = exc[exc.excess_kg.between(-15, 20) & ((exc.excess_kg * 2) % 5 == 0)]
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
bars = axes[0].bar(names, sit.success_pct, color=["#6b7280", "#dc2626", "#f59e0b", "#059669"])
for b, v in zip(bars, sit.success_pct):
    axes[0].annotate(f"{v:.1f}%", (b.get_x() + b.get_width() / 2, v),
                     xytext=(0, 3), textcoords="offset points", ha="center")
axes[0].set_ylabel("Final deadlift made (%)"); axes[0].set_ylim(0, 78)
axes[0].set_title("Contenders miss more than the hopeless")
axes[0].grid(axis="y", alpha=0.25)
axes[1].bar(exc.excess_kg, exc.n / 1000, width=2.2,
            color=["#dc2626" if abs(v) < 0.1 else "#2563eb" for v in exc.excess_kg])
axes[1].axvline(0, color="#dc2626", lw=1, ls="--")
axes[1].set_xlabel("Jump minus kilos needed to pass the next rival (kg)")
axes[1].set_ylabel("Lifters (thousands)")
axes[1].set_title("Jumps bunch at exactly enough (red)")
axes[1].grid(axis="y", alpha=0.25)
save(fig, "tournament_deadlift.png")

# 5. opposite Dots gradients
df = pd.read_csv(DATA / "third_success_by_dots.csv")
labels = ["<250", "250-300", "300-350", "350-400", "400-450", "450+"]
fig, ax = plt.subplots(figsize=(7.5, 4.2))
for lift, g in df.groupby("lift"):
    ax.plot(labels, g.success_pct, marker="o", lw=2.5, color=COLORS[lift], label=lift)
ax.set_xlabel("Dots score (strength relative to bodyweight)")
ax.set_ylabel("Third attempts made (%)")
ax.set_title("Elites gamble the deadlift, protect the bench")
ax.legend(frameon=False); ax.grid(axis="y", alpha=0.25)
save(fig, "dots_gradient.png")

# 6. era + model importance
era = pd.read_csv(DATA / "third_success_by_year.csv", index_col=0)
imp = pd.read_csv(DATA / "model_importance.csv").head(8).iloc[::-1]
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
for lift in ["Squat", "Bench", "Deadlift"]:
    axes[0].plot(era.index, era[lift], marker="o", ms=3, lw=2, color=COLORS[lift], label=lift)
axes[0].set_ylabel("Third attempts made (%)")
axes[0].set_title("Thirds are getting safer, slowly")
axes[0].legend(frameon=False); axes[0].grid(axis="y", alpha=0.25)
axes[1].barh(imp.feature, imp.auc_drop, color="#2563eb")
axes[1].set_xlabel("Permutation importance (AUC drop)")
axes[1].set_title("What predicts a made third?")
axes[1].grid(axis="x", alpha=0.25)
save(fig, "era_and_model.png")

print(json.loads((DATA / "summary.json").read_text())["model"])
