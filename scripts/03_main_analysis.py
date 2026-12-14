"""Step 3. Main analysis: burdens, priority lists, shortfall matrix and the compromise (minimax) list.

Runs the analysis three times:
  published  - low-income, low-access counts exactly as released (TractLOWI field as published)
  corrected  - primary correction:  B = round(LAPOP x min(1, ACS under-200% / POP2020))
  universe   - alternative correction: B = round(LAPOP x ACS under-200% / ACS poverty universe)

Outputs: results/main_results.json, results/tract_burdens.csv, results/shortfall_matrix_k27.csv
"""
import csv
import itertools

import numpy as np
from scipy.stats import spearmanr

from common import (K_MAIN, KS, NAMES, RESULTS, attainable, corrected_burdens, load_tracts, shortfall,
                    solve_minimax, topk, write_json)

T = load_tracts()
n, geoid, label, urban = T["n"], T["geoid"], T["label"], T["urban"]


def analyse(B):
    R = {}
    R["totals"] = {NAMES[e]: int(B[:, e].sum()) for e in range(6)}
    R["urban_totals"] = {NAMES[e]: int(B[urban == 1, e].sum()) for e in range(6)}
    R["rural_totals"] = {NAMES[e]: int(B[urban == 0, e].sum()) for e in range(6)}
    R["lowaccess_totals"] = {NAMES[e]: int(round(T["lapop"][:, e].sum())) for e in range(6)}
    R["lila_designated_tracts"] = {NAMES[e]: int(T["lila"][:, e].sum()) for e in range(6)}
    R["low_income_share_of_low_access_pct"] = {
        NAMES[e]: round(100 * B[:, e].sum() / T["lapop"][:, e].sum(), 1) for e in range(6)}
    lists = {k: [topk(B[:, e], k, geoid) for e in range(6)] for k in KS}
    L = [set(s) for s in lists[K_MAIN]]
    srt = np.sort(B, axis=0)[::-1]
    R["kth_value_27"] = {NAMES[e]: int(srt[K_MAIN - 1, e]) for e in range(6)}
    R["cutoff_gap_27_28"] = {NAMES[e]: int(srt[K_MAIN - 1, e] - srt[K_MAIN, e]) for e in range(6)}
    R["tracts_with_positive_burden"] = {NAMES[e]: int((B[:, e] > 0).sum()) for e in range(6)}
    freq = np.zeros(n, int)
    for s in L:
        freq[list(s)] += 1
    R["lists_27"] = {NAMES[e]: [label[i] for i in lists[K_MAIN][e]] for e in range(6)}
    R["persistent_27"] = sorted((label[i] for i in range(n) if freq[i] == 6), key=float)
    R["n_persistent_27"] = len(R["persistent_27"])
    R["n_union_27"] = int((freq > 0).sum())
    R["persistent_all_urban"] = bool(all(urban[i] == 1 for i in range(n) if freq[i] == 6))
    R["rural_in_any_list_27"] = sorted((label[i] for i in range(n) if freq[i] > 0 and urban[i] == 0), key=float)
    rho, ov = {}, {}
    for a, b in itertools.combinations(range(6), 2):
        rho[f"{NAMES[a]} | {NAMES[b]}"] = round(float(spearmanr(B[:, a], B[:, b]).statistic), 3)
        ov[f"{NAMES[a]} | {NAMES[b]}"] = len(L[a] & L[b])
    R["spearman_pairs"] = rho
    R["overlap_pairs_27"] = ov
    R["spearman_range"] = [min(rho.values()), max(rho.values())]
    R["overlap_range_27"] = [min(ov.values()), max(ov.values())]
    sd, dd = lists[K_MAIN][0], lists[K_MAIN][1]
    R["sd_vs_dd_1_10"] = {
        "overlap": len(set(sd) & set(dd)),
        "spearman": rho["SD 1/10 | DD 1/10"],
        "sd_list_under_dd": int(B[sd, 1].sum()),
        "dd_list_under_dd": int(B[dd, 1].sum()),
        "net_difference": int(B[dd, 1].sum() - B[sd, 1].sum()),
        "shortfall_pct": round(shortfall(B, sd, 1, K_MAIN), 2),
    }
    M = {NAMES[s]: {NAMES[e]: round(shortfall(B, lists[K_MAIN][s], e, K_MAIN), 2) for e in range(6)} for s in range(6)}
    R["matrix_27"] = M
    worst = max((M[a][b], a, b) for a in NAMES for b in NAMES)
    R["max_shortfall_27"] = {"pct": worst[0], "selection": worst[1], "evaluation": worst[2],
                             "list_contains": int(B[lists[K_MAIN][NAMES.index(worst[1])], NAMES.index(worst[2])].sum()),
                             "attainable": int(attainable(B, NAMES.index(worst[2]), K_MAIN))}
    R["single_list_summary_27"] = {}
    for s in range(6):
        sf = [shortfall(B, lists[K_MAIN][s], e, K_MAIN) for e in range(6)]
        R["single_list_summary_27"][NAMES[s]] = {
            "worst_pct": round(max(sf), 2), "worst_definition": NAMES[int(np.argmax(sf))],
            "mean_pct": round(float(np.mean(sf)), 2),
            "rural_tracts": int(sum(urban[i] == 0 for i in lists[K_MAIN][s]))}
    R["minimax"] = {}
    for k in KS:
        single = [max(shortfall(B, lists[k][s], e, k) for e in range(6)) for s in range(6)]
        S, w = solve_minimax(B, k)
        S2, w2 = solve_minimax(B, k, exclude=[S])
        sum_list = topk(B.sum(axis=1), k, geoid)
        sum_sf = [shortfall(B, sum_list, e, k) for e in range(6)]
        mm_sf = [shortfall(B, S, e, k) for e in range(6)]
        R["minimax"][k] = {
            "worst_pct": round(w, 3),
            "mean_pct": round(float(np.mean(mm_sf)), 3),
            "best_single_worst_pct": round(min(single), 3), "best_single": NAMES[int(np.argmin(single))],
            "improvement_pp": round(min(single) - w, 3),
            "next_best_distinct_pct": round(w2, 3), "next_best_replacements": k - len(set(S) & set(S2)),
            "sum_rule_worst_pct": round(max(sum_sf), 3),
            "sum_rule_worst_definition": NAMES[int(np.argmax(sum_sf))],
            "sum_rule_mean_pct": round(float(np.mean(sum_sf)), 3),
            "sum_rule_shared_with_minimax": len(set(sum_list) & set(S)),
            "sum_rule_rural_tracts": int(sum(urban[i] == 0 for i in sum_list)),
            "rural_tracts_in_minimax": int(sum(urban[i] == 0 for i in S)),
            "list": sorted((label[i] for i in S), key=float),
            "shortfalls_by_definition": {NAMES[e]: round(mm_sf[e], 3) for e in range(6)},
            "shared_with_single_lists": {NAMES[e]: len(set(S) & set(lists[k][e])) for e in range(6)},
        }
    R["minimax_27_contains_all_persistent"] = set(R["persistent_27"]) <= set(R["minimax"][K_MAIN]["list"])
    R["persistent_not_in_minimax_27"] = sorted(set(R["persistent_27"]) - set(R["minimax"][K_MAIN]["list"]), key=float)
    return R, lists


B_pub = T["B_pub"]
B_cor, share_cor = corrected_burdens(T, rule="primary")
B_alt, share_alt = corrected_burdens(T, rule="universe")
res = {}
lists = {}
for key, B in (("published", B_pub), ("corrected", B_cor), ("universe", B_alt)):
    res[key], lists[key] = analyse(B)


def compare(a, b):
    A, Bm = res[a], res[b]
    return {
        "top27_overlap_by_definition": {NAMES[e]: len(set(lists[a][K_MAIN][e]) & set(lists[b][K_MAIN][e])) for e in range(6)},
        "persistent_shared": len(set(A["persistent_27"]) & set(Bm["persistent_27"])),
        "persistent_only_first": sorted(set(A["persistent_27"]) - set(Bm["persistent_27"]), key=float),
        "persistent_only_second": sorted(set(Bm["persistent_27"]) - set(A["persistent_27"]), key=float),
        "minimax27_shared": len(set(A["minimax"][K_MAIN]["list"]) & set(Bm["minimax"][K_MAIN]["list"])),
        "minimax27_only_first": sorted(set(A["minimax"][K_MAIN]["list"]) - set(Bm["minimax"][K_MAIN]["list"]), key=float),
        "minimax27_only_second": sorted(set(Bm["minimax"][K_MAIN]["list"]) - set(A["minimax"][K_MAIN]["list"]), key=float),
    }


res["published_vs_corrected"] = compare("published", "corrected")
res["corrected_vs_universe"] = compare("corrected", "universe")
write_json(res, RESULTS / "main_results.json")

freq = {key: np.zeros(n, int) for key in ("published", "corrected")}
for key in freq:
    for e in range(6):
        freq[key][lists[key][K_MAIN][e]] += 1
mm = {key: set(res[key]["minimax"][K_MAIN]["list"]) for key in ("published", "corrected")}
with open(RESULTS / "tract_burdens.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["GEOID", "tract", "urban", "pop2020", "ACS_poverty_universe", "ACS_under_200pct",
                "ACS_at_or_above_200pct", "published_TractLOWI", "share_primary", "share_universe"]
               + [f"published_{x}" for x in NAMES] + [f"corrected_{x}" for x in NAMES]
               + ["lists_of_6_published", "lists_of_6_corrected", "compromise27_published", "compromise27_corrected"])
    for i in range(n):
        w.writerow([geoid[i], label[i], urban[i], int(T["pop"][i]), int(T["univ"][i]), int(T["under200"][i]),
                    int(T["over200"][i]), int(T["tract_lowi"][i]), round(share_cor[i], 4), round(share_alt[i], 4)]
                   + list(B_pub[i]) + list(B_cor[i])
                   + [freq["published"][i], freq["corrected"][i], int(label[i] in mm["published"]),
                      int(label[i] in mm["corrected"])])

with open(RESULTS / "shortfall_matrix_k27.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["selection \\ evaluation"] + NAMES)
    for s in NAMES:
        w.writerow([s] + [res["corrected"]["matrix_27"][s][e] for e in NAMES])
    w.writerow(["Compromise"] + [round(res["corrected"]["minimax"][K_MAIN]["shortfalls_by_definition"][e], 2) for e in NAMES])

c = res["corrected"]
print("totals", c["totals"])
print("persistent", c["n_persistent_27"], c["persistent_27"], "union", c["n_union_27"])
print("max shortfall", c["max_shortfall_27"])
print("minimax 27", c["minimax"][K_MAIN]["worst_pct"], "best single", c["minimax"][K_MAIN]["best_single_worst_pct"])
