"""Step 6. Figures 1-4 (PNG at 600 dpi and SVG) in figures/."""
import csv

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Polygon

from common import (FIGURES, K_MAIN, KS, NAMES, RESULTS, TRACT_BOUNDARIES, corrected_burdens, load_tracts,
                    read_json, shortfall, topk)

plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "font.size": 8, "axes.labelsize": 8,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.linewidth": .6, "svg.fonttype": "none",
                     "axes.spines.top": False, "axes.spines.right": False})
CM = 1 / 2.54
TEAL, ORANGE, PURPLE, SAND, GREY = "#1b6e69", "#d95f02", "#7b3294", "#e3ba79", "#b4c4c5"

T = load_tracts()
n, geoid, label, urban, pop = T["n"], T["geoid"], T["label"], T["urban"], T["pop"]
B, _ = corrected_burdens(T)
MAIN = read_json(RESULTS / "main_results.json")["corrected"]
SENS = read_json(RESULTS / "sensitivity_results.json")
places = read_json(RESULTS / "places_06083.json")


def save(fig, name):
    fig.savefig(FIGURES / f"{name}.png", dpi=600, facecolor="white")
    fig.savefig(FIGURES / f"{name}.svg", facecolor="white")
    plt.close(fig)


# ---------------- Figure 1: what the published low-income field contains ----------------
pov = np.array([float(r["poverty_rate"] or "nan") for r in T["rows"]])
ok = (pop >= 100) & ~np.isnan(pov)
fig, (a, b) = plt.subplots(1, 2, figsize=(15 * CM, 6.6 * CM), gridspec_kw={"wspace": .35})
lim = max(T["tract_lowi"].max(), T["over200"].max()) * 1.05 / 1000
a.plot([0, lim], [0, lim], color="#999999", lw=.7, ls="--", zorder=1)
a.scatter(T["over200"] / 1000, T["tract_lowi"] / 1000, s=9, color=TEAL, edgecolor="white", lw=.3, zorder=2)
a.set_xlim(0, lim); a.set_ylim(0, lim)
a.set_xlabel("ACS residents at or above 200% of poverty\n(table C17002, thousands)")
a.set_ylabel("Published TractLOWI (thousands)")
a.text(.04, .93, "108 of 108 tracts identical", transform=a.transAxes, fontsize=7)
a.text(-.22, 1.03, "A", transform=a.transAxes, fontweight="bold", fontsize=9)
b.scatter(pov[ok], 100 * T["tract_lowi"][ok] / pop[ok], s=9, color=ORANGE, edgecolor="white", lw=.3,
          label="Published field (TractLOWI)")
b.scatter(pov[ok], 100 * np.minimum(1, T["under200"][ok] / pop[ok]), s=9, color=TEAL, edgecolor="white", lw=.3,
          label="ACS count below 200% of poverty")
b.set_xlabel("Tract poverty rate (%)")
b.set_ylabel("Share of tract population counted\nas low income (%)")
b.set_ylim(0, 105)
b.legend(frameon=False, fontsize=6.5, loc="upper right", bbox_to_anchor=(1.02, 1.04), markerscale=1.8, handletextpad=.2)
b.text(-.22, 1.03, "B", transform=b.transAxes, fontweight="bold", fontsize=9)
fig.subplots_adjust(left=.1, right=.98, top=.93, bottom=.2)
save(fig, "Figure_1_lowincome_field")

# ---------------- Figure 2: maps ----------------
feats = read_json(TRACT_BOUNDARIES)["features"]
LAT0 = np.cos(np.radians(34.7))
KMX, KMY = 111.32 * LAT0, 110.9


def rings(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    return [np.asarray(p[0]) * [KMX, KMY] for p in polys]


shapes = {f["properties"]["GEOID"]: rings(f["geometry"]) for f in feats}
gi = {g: i for i, g in enumerate(geoid)}
lists27 = [topk(B[:, e], K_MAIN, geoid) for e in range(6)]
freq6 = np.zeros(n, int)
for L in lists27:
    freq6[L] += 1
best_name = SENS["compromise27"]["best_single"]
best = NAMES.index(best_name)
bs_set = set(lists27[best])
mm_set = {label.index(t) for t in SENS["compromise27"]["list"]}
# label offsets (points) chosen to keep tract labels apart
OFFSETS = {"22.05": (-20, 6), "22.10": (16, 12), "24.09": (0, 13), "20.09": (0, 13), "28.02": (0, 13),
           "29.34": (-24, -8), "29.37": (16, 10), "29.09": (-12, 14), "29.36": (0, -13), "30.07": (0, 14),
           "1.02": (10, 15), "6": (0, 13), "12.03": (0, 13), "12.08": (0, -13)}


def draw(ax, bbox, title, mode, scale_km, label_changes=False):
    for g, rr in shapes.items():
        if g not in gi:
            continue
        i = gi[g]
        if mode == "persist":
            col = TEAL if freq6[i] == 6 else SAND if freq6[i] else "#f2f2f2"
            hatch = None
        else:
            col = PURPLE if i in mm_set - bs_set else ORANGE if i in bs_set - mm_set else GREY if i in mm_set else "#f7f7f7"
            hatch = "////" if i in bs_set - mm_set else None
        for r in rr:
            ax.add_patch(Polygon(r, closed=True, facecolor=col, edgecolor="#666666", linewidth=.35, hatch=hatch))
    x0, y0, x1, y1 = bbox[0] * KMX, bbox[1] * KMY, bbox[2] * KMX, bbox[3] * KMY
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(True)
    ax.text(0.0, 1.02, title, transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom")
    sx, sy = x0 + .05 * (x1 - x0), y0 + .06 * (y1 - y0)
    ax.plot([sx, sx + scale_km], [sy, sy], color="black", lw=1.2)
    ax.text(sx, sy + .03 * (y1 - y0), f"{scale_km} km", fontsize=7)
    if label_changes:
        for i in sorted(mm_set ^ bs_set, key=lambda i: label[i]):
            cx, cy = T["lon"][i] * KMX, T["lat"][i] * KMY
            if x0 < cx < x1 and y0 < cy < y1:
                ax.annotate(label[i], (cx, cy), xytext=OFFSETS.get(label[i], (0, 13)), textcoords="offset points",
                            fontsize=6.5, ha="center", va="center", arrowprops=dict(arrowstyle="-", lw=.5),
                            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="#888888", lw=.3))


fig = plt.figure(figsize=(15 * CM, 21 * CM))
gs = fig.add_gridspec(3, 2, height_ratios=[1.5, .62, 1.05], left=.03, right=.97, top=.97, bottom=.02, hspace=.13, wspace=.06)
axA = fig.add_subplot(gs[0, :]); axC = fig.add_subplot(gs[1, :]); axB = fig.add_subplot(gs[2, 0])
sub = gs[2, 1].subgridspec(2, 1, height_ratios=[1.25, 1], hspace=.12)
axD = fig.add_subplot(sub[0]); axL = fig.add_subplot(sub[1]); axL.axis("off")
draw(axA, (-120.75, 34.30, -119.30, 35.17), "A", "persist", 20)
boxes = {"B": (-120.56, 34.83, -120.34, 35.02), "C": (-120.00, 34.385, -119.62, 34.475), "D": (-120.52, 34.62, -120.38, 34.70)}
for name, bx in boxes.items():
    axA.add_patch(plt.Rectangle((bx[0] * KMX, bx[1] * KMY), (bx[2] - bx[0]) * KMX, (bx[3] - bx[1]) * KMY,
                                fill=False, ec="black", lw=.7))
    axA.text(bx[0] * KMX, bx[3] * KMY + 1, name, fontsize=7, fontweight="bold")
PLACE_LABELS = {"Santa Maria city": ("Santa Maria", (8, 10)), "Lompoc city": ("Lompoc", (30, -2)),
                "Santa Barbara city": ("Santa Barbara", (10, 14)), "Goleta city": ("Goleta", (-6, 16)),
                "Solvang city": ("Solvang", (0, 12)), "New Cuyama CDP": ("New Cuyama", (0, 10)),
                "Vandenberg AFB CDP": ("Vandenberg SFB", (-28, 16)), "Guadalupe city": ("Guadalupe", (-24, -10))}
for p in places:
    if p["name"] in PLACE_LABELS:
        txt, off = PLACE_LABELS[p["name"]]
        axA.annotate(txt, (p["lon"] * KMX, p["lat"] * KMY), xytext=off, textcoords="offset points", fontsize=6.5,
                     ha="center", bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=.85),
                     arrowprops=dict(arrowstyle="-", lw=.4))
        axA.plot(p["lon"] * KMX, p["lat"] * KMY, "o", ms=1.8, color="black")
axA.annotate("N", xy=(.96, .93), xytext=(.96, .78), xycoords="axes fraction", ha="center",
             arrowprops={"arrowstyle": "-|>", "lw": .8}, fontsize=8)
draw(axB, boxes["B"], "B", "swap", 5, True)
draw(axC, boxes["C"], "C", "swap", 5, True)
draw(axD, boxes["D"], "D", "swap", 2, True)
nper = int((freq6 == 6).sum()); ncond = int(((freq6 > 0) & (freq6 < 6)).sum())
axL.legend(handles=[Patch(fc=TEAL, ec="#666", label=f"A: on all six lists ({nper})"),
                    Patch(fc=SAND, ec="#666", label=f"A: on one to five lists ({ncond})"),
                    Patch(fc="#f2f2f2", ec="#666", label=f"A: on no list ({n - nper - ncond})"),
                    Patch(fc=PURPLE, ec="#666", label=f"B-D: compromise list only ({len(mm_set - bs_set)})"),
                    Patch(fc=ORANGE, ec="#666", hatch="////", label=f"B-D: {best_name} list only ({len(bs_set - mm_set)})"),
                    Patch(fc=GREY, ec="#666", label=f"B-D: on both lists ({len(mm_set & bs_set)})")],
           loc="center left", frameon=False, fontsize=7)
save(fig, "Figure_2_priority_maps")

# ---------------- Figure 3: shortfall matrix ----------------
S_mm = sorted(mm_set)
M = np.array([[shortfall(B, lists27[s], e, K_MAIN) for e in range(6)] for s in range(6)]
             + [[shortfall(B, S_mm, e, K_MAIN) for e in range(6)]])
fig, ax = plt.subplots(figsize=(15 * CM, 11 * CM))
im = ax.imshow(M, cmap="YlGnBu", vmin=0, vmax=50)
ax.set_xticks(range(6), NAMES); ax.set_yticks(range(7), NAMES + ["Compromise"])
ax.set_xlabel("Evaluation definition"); ax.set_ylabel("Definition used to build the list")
ax.axhline(5.5, color="black", lw=1.2)
for s in ax.spines.values():
    s.set_visible(False)
for i in range(7):
    for j in range(6):
        ax.text(j, i, f"{M[i, j]:.1f}", ha="center", va="center", fontsize=7.5, color="white" if M[i, j] > 27 else "black")
cb = fig.colorbar(im, ax=ax, fraction=.046, pad=.03, ticks=[0, 10, 20, 30, 40, 50])
cb.set_label("Shortfall (%)")
fig.tight_layout()
save(fig, "Figure_3_shortfall_matrix")

# ---------------- Figure 4: list size, alternatives and uncertainty ----------------
incl = {}
with open(RESULTS / "inclusion_frequency.csv") as f:
    for r in csv.DictReader(f):
        incl[r["tract"]] = float(r["inclusion_frequency"])
fig = plt.figure(figsize=(15 * CM, 17 * CM))
gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.15], hspace=.45, wspace=.34, left=.1, right=.97, top=.95, bottom=.08)
a = fig.add_subplot(gs[0, 0]); b = fig.add_subplot(gs[0, 1]); c = fig.add_subplot(gs[1, :])
byk = SENS["by_k"]
for key, lab, st in (("best_single", "Best single-definition list", dict(color=ORANGE, marker="s")),
                     ("sum_rule", "Sum of six burdens", dict(color="#666666", marker="^", ls="--")),
                     ("compromise", "Compromise list", dict(color=TEAL, marker="o"))):
    ys = [byk[str(k)][key] for k in KS]
    a.plot(KS, ys, lw=1.2, ms=4, label=lab, **st)
    off = {"best_single": (0, 5), "sum_rule": (11, 1), "compromise": (0, -10)}[key]
    for k, y in zip(KS, ys):
        a.annotate(f"{y:.1f}", (k, y), xytext=off, textcoords="offset points", ha="center", fontsize=6.5)
a.set_xticks(KS); a.set_xlabel("Tracts selected, $k$"); a.set_ylabel("Worst shortfall (%)")
a.set_ylim(0, 44); a.set_xlim(7, 44); a.legend(frameon=False, fontsize=6.5)
a.text(-.22, 1.04, "A", transform=a.transAxes, fontweight="bold", fontsize=9)
alw = SENS["near_optimal"]["max_replacements_by_allowance_pp"]
tols = list(alw)
reps = [alw[t]["replacements"] for t in tols]
b.bar(range(len(tols)), reps, color=TEAL, width=.6)
b.set_xticks(range(len(tols)), [str(t) for t in tols])
for i, v in enumerate(reps):
    b.text(i, v + .1, str(v), ha="center", fontsize=7)
b.set_xlabel("Allowed increase in worst shortfall\n(percentage points)")
b.set_ylabel("Most tracts that can be replaced")
b.text(-.22, 1.04, "B", transform=b.transAxes, fontweight="bold", fontsize=9)
order = [t for t in sorted(incl, key=lambda t: (-incl[t], float(t))) if incl[t] > 0.01]
c.bar(range(len(order)), [100 * incl[t] for t in order],
      color=[TEAL if label.index(t) in mm_set else "#bbbbbb" for t in order])
c.axhline(95, color="black", lw=.6, ls=":"); c.axhline(5, color="black", lw=.6, ls=":")
c.set_xticks(range(len(order)), order, rotation=90, fontsize=5.5)
c.set_ylabel("Share of draws selected (%)"); c.set_xlim(-.7, len(order) - .3)
c.set_xlabel("Census tract")
c.legend(handles=[Patch(fc=TEAL, label="On the point-estimate compromise list"), Patch(fc="#bbbbbb", label="Not on it")],
         frameon=False, fontsize=6.5, loc="center right")
c.text(-.085, 1.03, "C", transform=c.transAxes, fontweight="bold", fontsize=9)
save(fig, "Figure_4_sensitivity")
print("figures written to", FIGURES)
