"""Step 4. Sensitivity and uncertainty analyses on the corrected (primary-rule) burdens.

A. persistence by list size        E. near-optimal alternatives
B. rate-based ranking              F. straight-line to driving switch at 1/10 miles
C. reduced tract universe          G. compromise list across list sizes, with baselines
D. leave one definition out        H. sampling uncertainty from ACS margins of error (500 draws)

Outputs: results/sensitivity_results.json, results/inclusion_frequency.csv
"""
import csv

import numpy as np

from common import (K_MAIN, KS, NAMES, RESULTS, attainable, corrected_burdens, load_tracts, shortfall,
                    solve_minimax, topk, write_json)

T = load_tracts()
n, geoid, label, urban, pop = T["n"], T["geoid"], T["label"], T["urban"], T["pop"]
B, _ = corrected_burdens(T)
R = {}
byfloat = lambda xs: sorted(xs, key=float)


def descriptive_set(b, k):
    """Tracts at or above the kth largest value (ties included), excluding zero burden."""
    kth = np.sort(b)[::-1][k - 1]
    return {i for i in range(len(b)) if b[i] >= kth and b[i] > 0}


# A. persistence by list size
R["persistence_by_k"] = {}
for k in KS:
    sets = [descriptive_set(B[:, e], k) for e in range(6)]
    R["persistence_by_k"][k] = {"persistent": len(set.intersection(*sets)), "union": len(set.union(*sets)),
                                "list_sizes_with_ties": [len(s) for s in sets]}

# B. rate-based ranking (burden per resident)
rate = np.where(pop[:, None] > 0, B / np.where(pop > 0, pop, 1)[:, None], 0.0)
cnt_sets = [descriptive_set(B[:, e], K_MAIN) for e in range(6)]
rate_sets = [descriptive_set(rate[:, e], K_MAIN) for e in range(6)]
pc, pr = set.intersection(*cnt_sets), set.intersection(*rate_sets)
S_rate, w_rate = solve_minimax(np.rint(rate * 1e6).astype(float), K_MAIN)
R["rate_based"] = {"persistent_rate": len(pr), "union_rate": len(set.union(*rate_sets)), "persistent_count": len(pc),
                   "persistent_both": len(pc & pr), "rate_persistent_tracts": byfloat(label[i] for i in pr),
                   "rural_in_rate_persistent": byfloat(label[i] for i in pr if urban[i] == 0),
                   "rural_in_any_rate_list": byfloat(label[i] for i in set.union(*rate_sets) if urban[i] == 0),
                   "compromise_rate_worst_pct": round(w_rate, 3),
                   "compromise_rate_rural_tracts": byfloat(label[i] for i in S_rate if urban[i] == 0)}

# compromise list and its best single-definition comparator at k = 27
S_mm, w_mm = solve_minimax(B, K_MAIN)
lists27 = [topk(B[:, e], K_MAIN, geoid) for e in range(6)]
single_worst = [max(shortfall(B, lists27[s], e, K_MAIN) for e in range(6)) for s in range(6)]
best = int(np.argmin(single_worst))
R["compromise27"] = {
    "worst_pct": round(w_mm, 3), "list": byfloat(label[i] for i in S_mm),
    "by_definition": {NAMES[e]: round(shortfall(B, S_mm, e, K_MAIN), 3) for e in range(6)},
    "mean_pct": round(float(np.mean([shortfall(B, S_mm, e, K_MAIN) for e in range(6)])), 3),
    "best_single": NAMES[best], "best_single_worst_pct": round(single_worst[best], 3),
    "best_single_mean_pct": round(float(np.mean([shortfall(B, lists27[best], e, K_MAIN) for e in range(6)])), 3),
    "residents_fewer_than_each_optimum": {NAMES[e]: int(attainable(B, e, K_MAIN) - B[S_mm, e].sum()) for e in range(6)},
    "residents_fewer_than_best_single_under_its_definition": int(B[lists27[best], best].sum() - B[S_mm, best].sum()),
    "shared_with_best_single": len(set(S_mm) & set(lists27[best])),
    "enters_vs_best_single": byfloat(label[i] for i in set(S_mm) - set(lists27[best])),
    "leaves_vs_best_single": byfloat(label[i] for i in set(lists27[best]) - set(S_mm)),
}

# C. reduced universe: drop group-quarters-flagged tracts and tracts under 100 residents
keep = [i for i in range(n) if T["gq_flag"][i] != 1 and pop[i] >= 100]
Bk, idk = B[keep], [geoid[i] for i in keep]
R["reduced_universe"] = {"tracts": len(keep), "excluded": byfloat(label[i] for i in range(n) if i not in keep)}
for k in (26, 27):
    sets = [set(topk(Bk[:, e], k, idk)) for e in range(6)]
    Sk, wk = solve_minimax(Bk, k)
    R["reduced_universe"][k] = {"persistent": len(set.intersection(*sets)),
                                "sd_to_dd_1_10_shortfall_pct": round(shortfall(Bk, topk(Bk[:, 0], k, idk), 1, k), 3),
                                "compromise_worst_pct": round(wk, 3)}

# D. leave one definition out
R["leave_one_out"] = {}
for e in range(6):
    S, w = solve_minimax(B, K_MAIN, specs=[x for x in range(6) if x != e])
    R["leave_one_out"][NAMES[e]] = {"tracts_changed": K_MAIN - len(set(S) & set(S_mm)), "worst_on_all_six_pct": round(w, 3)}

# E. near-optimal alternatives
S2, w2 = solve_minimax(B, K_MAIN, exclude=[S_mm])
R["near_optimal"] = {"next_best_pct": round(w2, 3), "next_best_gap_pp": round(w2 - w_mm, 3),
                     "next_best_replacements": K_MAIN - len(set(S2) & set(S_mm)), "max_replacements_by_allowance_pp": {}}
for tol in (0.0, 0.1, 0.5, 1.0, 2.0):
    S, w = solve_minimax(B, K_MAIN, fix_z=w_mm + tol + 1e-9, minimise_overlap_with=S_mm)
    R["near_optimal"]["max_replacements_by_allowance_pp"][tol] = {
        "replacements": K_MAIN - len(set(S) & set(S_mm)), "attained_worst_pct": round(w, 3)}

# F. straight-line to driving switch at 1/10
sd, dd = set(lists27[0]), set(lists27[1])
ent = sorted(dd - sd, key=lambda i: -B[i, 1])
lea = sorted(sd - dd, key=lambda i: -B[i, 1])
R["sd_to_dd_switch"] = {
    "shared": len(sd & dd),
    "entering": [{"tract": label[i], "urban": int(urban[i]), "SD": int(B[i, 0]), "DD": int(B[i, 1])} for i in ent],
    "leaving": [{"tract": label[i], "urban": int(urban[i]), "SD": int(B[i, 0]), "DD": int(B[i, 1])} for i in lea],
    "entering_dd_burden": int(B[ent, 1].sum()), "leaving_dd_burden": int(B[lea, 1].sum()),
    "county_dd_total": int(B[:, 1].sum()),
    "sd_list_share_of_county_pct": round(100 * B[list(sd), 1].sum() / B[:, 1].sum(), 1),
    "dd_list_share_of_county_pct": round(100 * B[list(dd), 1].sum() / B[:, 1].sum(), 1)}

# G. compromise list and baselines across list sizes
R["by_k"] = {}
for k in KS:
    Lk = [topk(B[:, e], k, geoid) for e in range(6)]
    sw = [max(shortfall(B, Lk[s], e, k) for e in range(6)) for s in range(6)]
    S, w = solve_minimax(B, k)
    sm = topk(B.sum(axis=1), k, geoid)
    R["by_k"][k] = {"compromise": round(w, 3), "best_single": round(min(sw), 3), "best_single_name": NAMES[int(np.argmin(sw))],
                    "sum_rule": round(max(shortfall(B, sm, e, k) for e in range(6)), 3),
                    "rural_in_compromise": int(sum(urban[i] == 0 for i in S))}


# H. sampling uncertainty in the ACS under-200% counts
def under200_se(i):
    """Standard error of the sum of the six C17002 cells below 2.00: root sum of squared MOEs,
    counting the MOE of zero-valued cells once (the largest), divided by 1.645."""
    r = T["rows"][i]
    sq, zero_moes = 0.0, []
    for j in range(2, 8):
        e, m = r[f"C17002_00{j}E"], r[f"C17002_00{j}M"]
        if m in ("", None) or float(m) < 0:
            continue
        e, m = float(e), float(m)
        if e == 0:
            zero_moes.append(m)
        else:
            sq += m * m
    if zero_moes:
        sq += max(zero_moes) ** 2
    return np.sqrt(sq) / 1.645


se = np.array([under200_se(i) for i in range(n)])
rng = np.random.default_rng(20261115)
DRAWS = 500
incl = np.zeros(n)
identical, mm_w, point_w, bs_w, overlaps, beats = 0, [], [], [], [], 0
for _ in range(DRAWS):
    u = np.clip(rng.normal(T["under200"], se), 0, None)
    Bd, _ = corrected_burdens(T, under200=u)
    if (np.sort(Bd, axis=0)[::-1][:K_MAIN].sum(axis=0) <= 0).any():
        continue
    S, w = solve_minimax(Bd, K_MAIN)
    incl[S] += 1
    identical += int(S == S_mm)
    overlaps.append(len(set(S) & set(S_mm)))
    mm_w.append(w)
    pw = max(shortfall(Bd, S_mm, e, K_MAIN) for e in range(6))
    point_w.append(pw)
    Ld = [topk(Bd[:, e], K_MAIN, geoid) for e in range(6)]
    bw = min(max(shortfall(Bd, Ld[s], e, K_MAIN) for e in range(6)) for s in range(6))
    bs_w.append(bw)
    beats += int(pw < bw)
D = len(mm_w)
incl /= D
q = lambda a: [round(float(x), 2) for x in np.percentile(a, [5, 50, 95])]
core = [i for i in range(n) if incl[i] >= 0.95]
contested = [i for i in range(n) if 0.05 <= incl[i] < 0.95]
pos = T["under200"] > 0
R["uncertainty"] = {
    "draws": D, "seed": 20261115,
    "median_relative_se_of_under200": round(float(np.median(se[pos] / T["under200"][pos])), 3),
    "reoptimised_list_identical_pct": round(100 * identical / D, 1),
    "overlap_with_point_list_mean_min": [round(float(np.mean(overlaps)), 1), int(min(overlaps))],
    "point_list_worst_pct_5_50_95": q(point_w), "reoptimised_worst_pct_5_50_95": q(mm_w),
    "best_single_worst_pct_5_50_95": q(bs_w), "point_list_beats_best_single_pct": round(100 * beats / D, 1),
    "stable_core_ge95": byfloat(label[i] for i in core), "n_core": len(core),
    "contested_5_to_95": byfloat(label[i] for i in contested), "n_contested": len(contested),
    "point_list_members_below_50pct": byfloat(label[i] for i in S_mm if incl[i] < 0.5),
    "core_all_urban": bool(all(urban[i] == 1 for i in core)),
    "rural_ever_selected": byfloat(label[i] for i in range(n) if urban[i] == 0 and incl[i] > 0),
}
freq6 = np.zeros(n, int)
for L in lists27:
    freq6[L] += 1
with open(RESULTS / "inclusion_frequency.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["GEOID", "tract", "urban", "in_point_compromise_list", "inclusion_frequency", "lists_of_6"])
    for i in sorted(range(n), key=lambda i: (-incl[i], geoid[i])):
        w.writerow([geoid[i], label[i], int(urban[i]), int(i in S_mm), round(float(incl[i]), 3), int(freq6[i])])

write_json(R, RESULTS / "sensitivity_results.json")
print({k: R["uncertainty"][k] for k in ("draws", "n_core", "n_contested", "point_list_beats_best_single_pct")})
