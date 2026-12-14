"""Confirm that the numbers quoted in report/report.md match the regenerated results.

Each check formats a value from results/ and requires the resulting phrase to appear in the text.
Run after the analysis scripts:  python report/check_numbers.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
text = re.sub(r"\s+", " ", (ROOT / "report" / "report.md").read_text(encoding="utf-8"))
J = lambda f: json.loads((RES / f).read_text(encoding="utf-8"))
M, S, A, L = J("main_results.json"), J("sensitivity_results.json"), J("study_area_summary.json"), J("lowincome_field_check.json")
C, P = M["corrected"], M["published"]
mm = C["minimax"]["27"]
U = S["uncertainty"]
f1 = lambda x: f"{x:.1f}"
n0 = lambda x: f"{int(round(x)):,}"
words = {2: "two", 3: "three", 4: "four", 7: "seven", 8: "eight", 9: "nine", 14: "fourteen", 16: "sixteen", 20: "twenty",
         23: "twenty-three", 26: "twenty-six", 27: "twenty-seven", 29: "Twenty-nine", 50: "fifty"}
sub = A["subregions"]
lc, ln = L["county"], L["national"]
ratio_1_10 = C["lowaccess_totals"]["DD 1/10"] / C["lowaccess_totals"]["SD 1/10"]
li = C["low_income_share_of_low_access_pct"]
pli = P["low_income_share_of_low_access_pct"]
sw = S["sd_to_dd_switch"]
td = A["tract_details"]
drop = A["published_persistent_dropped_after_correction"]

checks = [
    # abstract and introduction
    ("misses up to {} percent", f1(C["max_shortfall_27"]["pct"])),
    ("only {} tracts appear on all six lists", words[C["n_persistent_27"]]),
    ("limits it to {} percent, against {} percent", (f1(mm["worst_pct"]), f1(mm["best_single_worst_pct"]))),
    ("only {} tracts are selected in at least 95 percent", words[U["n_core"]]),
    ("counts {} times as many residents", f1(ratio_1_10)),
    # study area
    ("had {} residents in the 2020 Census", n0(A["county"]["pop2020"])),
    ("its {} tracts hold {} percent", (str(sub["South Coast"]["tracts"]), f1(sub["South Coast"]["pop_share_pct"]))),
    ("Santa Maria Valley ({} tracts, {} percent", (str(sub["Santa Maria Valley"]["tracts"]), f1(sub["Santa Maria Valley"]["pop_share_pct"]))),
    ("Vandenberg Space Force Base ({} tracts, {} percent)", (str(sub["Lompoc Valley"]["tracts"]), f1(sub["Lompoc Valley"]["pop_share_pct"]))),
    ("Santa Ynez Valley ({} tracts, {} percent)", (str(sub["Santa Ynez Valley"]["tracts"]), f1(sub["Santa Ynez Valley"]["pop_share_pct"]))),
    ("a single tract of {} residents", n0(sub["Cuyama Valley"]["pop2020"])),
    ("{} percent of county residents for whom poverty status", f1(A["county"]["under200_share_of_universe_pct"])),
    ("The share is {} percent on the South Coast and {} percent in the Santa Maria Valley",
     (f1(sub["South Coast"]["under200_share_of_universe_pct"]), f1(sub["Santa Maria Valley"]["under200_share_of_universe_pct"]))),
    ("reaches {} percent in the tract that contains the city of Guadalupe", f1(td["25.04"]["under200_share_of_universe_pct"])),
    ("rural tracts hold {} percent of the population", f1(A["county"]["rural_pop_share_pct"])),
    # low-income field
    ("identical in all {} county tracts", str(lc["tracts_TractLOWI_equals_C17002_008E"])),
    ("identical in {} of the file's {} tracts", (n0(ln["exact_matches"]), n0(ln["sram_tracts"]))),
    ("the published total is {}, against a true under-200-percent population of {} ({} percent",
     (n0(lc["county_TractLOWI"]), n0(lc["county_under_200pct"]), f1(lc["county_under_200pct_share_of_universe_pct"]))),
    ("(correlation −{})", f"{abs(lc['corr_TractLOWI_share_vs_poverty_rate']):.2f}"),
    ("(+{}; Figure 1B)", f"{lc['corr_under200_share_vs_poverty_rate']:.2f}"),
    ("the same {} persistent tracts and {} of the same", (words[M["corrected_vs_universe"]["persistent_shared"]], words[M["corrected_vs_universe"]["minimax27_shared"]])),
    ("median relative standard error of a tract's under-200-percent count is {} percent", f"{100 * U['median_relative_se_of_under200']:.0f}"),
    # results 5.1
    ("range from {} residents under SD 1/20 to {} under DD 0.5/10, a factor of {}",
     (n0(C["totals"]["SD 1/20"]), n0(C["totals"]["DD 0.5/10"]), f1(C["totals"]["DD 0.5/10"] / C["totals"]["SD 1/20"]))),
    ("rises from {} under straight-line distance to {} under driving distance, a ratio of {}",
     (n0(C["totals"]["SD 1/10"]), n0(C["totals"]["DD 1/10"]), f1(C["totals"]["DD 1/10"] / C["totals"]["SD 1/10"]))),
    ("make up {} to {} percent of the low-access population", (f"{min(li.values()):.0f}", f"{max(li.values()):.0f}")),
    ("that share was {} to {} percent", (f"{min(pli.values()):.0f}", f"{max(pli.values()):.0f}")),
    ("contribute between {} and {} residents", (str(min(C["rural_totals"].values())), str(max(C["rural_totals"].values())))),
    # results 5.2
    ("share {} of twenty-seven tracts", words[C["sd_vs_dd_1_10"]["overlap"]]),
    ("the straight-line list contains {} low-income, low-access residents and the driving list {}",
     (n0(C["sd_vs_dd_1_10"]["sd_list_under_dd"]), n0(C["sd_vs_dd_1_10"]["dd_list_under_dd"]))),
    ("The difference of {} is a {} percent shortfall", (n0(C["sd_vs_dd_1_10"]["net_difference"]), f1(C["sd_vs_dd_1_10"]["shortfall_pct"]))),
    ("Seven tracts enter with a combined driving-distance burden of {} and seven leave with {}",
     (n0(sw["entering_dd_burden"]), n0(sw["leaving_dd_burden"]))),
    ("rank correlations range from {} to {} and list overlaps from {} to {} tracts",
     (f"{C['spearman_range'][0]:.2f}", f"{C['spearman_range'][1]:.2f}", words[C["overlap_range_27"][0]], words[C["overlap_range_27"][1]])),
    ("the DD 0.5/10 list contains {} of the {} residents attainable under SD 1/10",
     (n0(C["max_shortfall_27"]["list_contains"]), n0(C["max_shortfall_27"]["attainable"]))),
    ("almost as large ({} percent)", f1(C["matrix_27"]["SD 1/10"]["DD 0.5/10"])),
    ("worst shortfall of at least {} percent (Table 2)", f1(min(v["worst_pct"] for v in C["single_list_summary_27"].values()))),
    ("{} tracts are persistent and {} appear on at least one list", (words[C["n_persistent_27"]].capitalize(), words[C["n_union_27"]])),
    ("{} tracts are on every list of ten, {} on every list of twenty, and {} on every list of forty",
     (words[S["persistence_by_k"]["10"]["persistent"]], words[S["persistence_by_k"]["20"]["persistent"]], words[S["persistence_by_k"]["40"]["persistent"]])),
    # results 5.3
    ("worst shortfall of {} percent, against {} percent for DD 1/20", (f1(mm["worst_pct"]), f1(mm["best_single_worst_pct"]))),
    ("DD 1/10 ({} percent), DD 0.5/10 ({}), SD 1/10 ({}), and DD 1/20 ({})",
     tuple(f1(mm["shortfalls_by_definition"][d]) for d in ("DD 1/10", "DD 0.5/10", "SD 1/10", "DD 1/20"))),
    ("Its mean shortfall across the six definitions ({} percent) is higher than that of the DD 1/20 list ({} percent)",
     (f1(S["compromise27"]["mean_pct"]), f1(S["compromise27"]["best_single_mean_pct"]))),
    ("it contains {} fewer residents than that list", n0(S["compromise27"]["residents_fewer_than_best_single_under_its_definition"])),
    ("baseline reaches {} percent at", f1(mm["sum_rule_worst_pct"])),
    ("improves on the simplest rule by {} percentage points", f1(mm["sum_rule_worst_pct"] - mm["worst_pct"])),
    ("the compromise list reaches {}, {}, and {} percent, against {}, {}, and {} percent",
     tuple(f1(S["by_k"][k]["compromise"]) for k in ("10", "20", "40")) + tuple(f1(S["by_k"][k]["best_single"]) for k in ("10", "20", "40"))),
    ("it is worse ({} percent) than the best single definition", f1(S["by_k"]["10"]["sum_rule"])),
    ("shares {} tracts with the DD 1/20 list", words[S["compromise27"]["shared_with_best_single"]]),
    ("tract 24.09 has {} low-income, low-access resident under SD 1/10 and {} under DD 0.5/10", None),
    ("where {} percent of residents are below twice the poverty level, which appears", f1(td["25.04"]["under200_share_of_universe_pct"])),
    # results 5.4
    ("differ by {} residents", ", ".join(str(v) for v in list(C["cutoff_gap_27_28"].values())[:-1]) + ", and " + str(list(C["cutoff_gap_27_28"].values())[-1])),
    ("the twenty-seventh tract has ten residents", None if C["kth_value_27"]["SD 1/10"] == 10 else "MISMATCH"),
    ("The next-best list is {} percentage points worse and differs by one tract", f"{S['near_optimal']['next_best_gap_pp']:.2f}"),
    ("permits {} or {} replacements", (words[S["near_optimal"]["max_replacements_by_allowance_pp"]["0.5"]["replacements"]],
                                       words[S["near_optimal"]["max_replacements_by_allowance_pp"]["2.0"]["replacements"]])),
    ("changes {} tracts and raises the worst shortfall across all six definitions to {} percent",
     (words[S["leave_one_out"]["DD 0.5/10"]["tracts_changed"]], f1(S["leave_one_out"]["DD 0.5/10"]["worst_on_all_six_pct"]))),
    ("median worst shortfall of {} percent (5th to 95th percentile, {} to {})", tuple(f1(x) for x in [U["point_list_worst_pct_5_50_95"][i] for i in (1, 0, 2)])),
    ("against {} percent ({} to {}) for the best single-definition list", tuple(f1(x) for x in [U["best_single_worst_pct_5_50_95"][i] for i in (1, 0, 2)])),
    ("does better in {} percent of draws", f1(U["point_list_beats_best_single_pct"])),
    ("in only {} percent of draws, sharing on average {} of its 27 tracts",
     (f1(U["reoptimised_list_identical_pct"]), f1(U["overlap_with_point_list_mean_min"][0]))),
    ("selected in at least 95 percent of draws: {}", ", ".join(U["stable_core_ge95"][:-1]) + ", and " + U["stable_core_ge95"][-1]),
    ("{} are selected in between 5 and 95 percent", words[U["n_contested"]]),
    ("Six of the nine are also persistent", None if len(set(U["stable_core_ge95"]) & set(C["persistent_27"])) == 6 else "MISMATCH"),
    # results 5.5
    ("{} rural tracts appear on any single-definition list", words[len(C["rural_in_any_list_27"])].capitalize()),
    ("at most {} percent of any definition's burden", f1(A["rural_max_burden_share_pct"])),
    ("rural tracts hold {} percent of the population", f1(A["county"]["rural_pop_share_pct"])),
    # discussion
    ("correlate at {} and share", f"{C['sd_vs_dd_1_10']['spearman']:.2f}"),
    ("only {} percent of residents are below twice the poverty level", f1(td["15"]["under200_share_of_universe_pct"])),
    ("nine of the fifteen persistent tracts drop out", None if (drop["n"], P["n_persistent_27"]) == (9, 15) else "MISMATCH"),
    ("between {} and {} percent of residents are below twice the poverty level, against {} percent countywide",
     (f1(drop["under200_share_range_pct"][0]), f1(drop["under200_share_range_pct"][1]), f1(A["county"]["under200_share_of_universe_pct"]))),
]

# value-only checks for phrases with fixed wording
fixed = {"tract 24.09": (1, 1044)}
import csv
row = {r["tract"]: r for r in csv.DictReader(open(RES / "tract_burdens.csv"))}["24.09"]
if (int(row["corrected_SD 1/10"]), int(row["corrected_DD 0.5/10"])) != fixed["tract 24.09"]:
    checks.append(("24.09 values", "MISMATCH"))

failed = 0
for template, val in checks:
    if val is None:
        continue
    if val == "MISMATCH":
        print("FAIL (value):", template)
        failed += 1
        continue
    vals = val if isinstance(val, tuple) else (val,)
    phrase = template.format(*vals)
    if phrase not in text:
        print("FAIL:", phrase)
        failed += 1
print(f"{len(checks) - failed} of {len(checks)} checks passed")
sys.exit(1 if failed else 0)
