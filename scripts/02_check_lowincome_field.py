"""Step 2. Test what the SRAM low-income population field (TractLOWI) actually contains.

USDA documents TractLOWI as the tract count of low-income residents (family income at or below
200 percent of the federal poverty threshold). This script compares it with ACS 2020-2024 table
C17002 (ratio of income to poverty level), whose final row C17002_008 counts residents at or
ABOVE 2.00 times the poverty level.

County check: all Santa Barbara County tracts.
National check: every tract in the SRAM file. Connecticut tracts are matched on the six-digit
tract code, because the 2020-2024 ACS uses Connecticut's planning-region county codes while
SRAM uses the 2020 county codes.

Outputs: results/lowincome_field_check.json, results/lowincome_field_county.csv
"""
import csv
from collections import Counter

import numpy as np

from common import ACS_US, RESULTS, load_tracts, read_json, sram_rows, write_json

# ---------------- county ----------------
T = load_tracts()
pop, lowi, over, univ, under = T["pop"], T["tract_lowi"], T["over200"], T["univ"], T["under200"]
exact = int(np.sum(np.abs(lowi - over) < 0.5))
rows = T["rows"]
pov = np.array([float(r["poverty_rate"] or "nan") for r in rows])
mfi = np.array([float(r["median_family_income"] or "nan") for r in rows])
ok = (pop > 0) & ~np.isnan(pov)
share_pub = np.where(pop > 0, lowi / np.where(pop > 0, pop, 1), np.nan)
share_true = np.where(pop > 0, under / np.where(pop > 0, pop, 1), np.nan)
ok_inc = ok & ~np.isnan(mfi)
# published low-income, low-access counts vs the proportional allocation implied by TractLOWI
implied = T["lapop"] * np.where(pop > 0, lowi / np.where(pop > 0, pop, 1), 0)[:, None]
county = {
    "tracts": T["n"],
    "tracts_TractLOWI_equals_C17002_008E": exact,
    "county_TractLOWI": int(lowi.sum()),
    "county_C17002_008E_at_or_above_200pct": int(over.sum()),
    "county_C17002_001E_poverty_universe": int(univ.sum()),
    "county_under_200pct": int(under.sum()),
    "county_under_200pct_share_of_universe_pct": round(100 * under.sum() / univ.sum(), 1),
    "county_POP2020": int(pop.sum()),
    "TractLOWI_share_of_population_pct": round(100 * lowi.sum() / pop.sum(), 1),
    "corr_TractLOWI_share_vs_poverty_rate": round(float(np.corrcoef(share_pub[ok], pov[ok])[0, 1]), 2),
    "corr_under200_share_vs_poverty_rate": round(float(np.corrcoef(share_true[ok], pov[ok])[0, 1]), 2),
    "corr_TractLOWI_share_vs_median_family_income": round(float(np.corrcoef(share_pub[ok_inc], mfi[ok_inc])[0, 1]), 2),
    "max_abs_dev_published_LALOWI_vs_proportional_allocation": round(float(np.max(np.abs(T["B_pub"] - implied))), 2),
}
with open(RESULTS / "lowincome_field_county.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["GEOID", "tract", "urban", "pop2020", "poverty_rate", "TractLOWI", "C17002_001E", "C17002_008E",
                "under_200pct"])
    for i in range(T["n"]):
        w.writerow([T["geoid"][i], T["label"][i], T["urban"][i], int(pop[i]), rows[i]["poverty_rate"], int(lowi[i]),
                    int(univ[i]), int(over[i]), int(under[i])])

# ---------------- national ----------------
raw = read_json(ACS_US)["response"]["data"]
h = {k: i for i, k in enumerate(raw[0])}
num = lambda v: float(v) if v not in (None, "") else None
acs, acs_ct = {}, {}
for r in raw[1:]:
    g = r[h["GEO_ID"]][-11:]
    rec = (num(r[h["C17002_001E"]]), num(r[h["C17002_008E"]]))
    acs[g] = rec
    if g.startswith("09"):
        acs_ct.setdefault(g[-6:], []).append(rec)

status = Counter()
sums = dict(TractLOWI=0.0, C17002_008E=0.0, universe=0.0)
over_pop = over_pop_exact = 0
ct_ambiguous = 0
for r in sram_rows("SRAM General Tract Characteristics Data.csv"):
    g = r["CensusTract20"].zfill(11)
    lowi_v, pop_v = num(r["TractLOWI"]), num(r["POP2020"]) or 0
    rec, how = acs.get(g), "id"
    if rec is None and g.startswith("09"):
        cands = acs_ct.get(g[-6:], [])
        if len(cands) == 1:
            rec, how = cands[0], "ct_tract_code"
        elif len(cands) > 1:
            ct_ambiguous += 1
    if lowi_v is None:
        status["TractLOWI blank"] += 1
        continue
    if rec is None or rec[1] is None:
        status["no comparable ACS value"] += 1
        continue
    d = abs(lowi_v - rec[1])
    key = "exact match" if d < 0.5 else "differs"
    status[f"{key} ({'tract ID' if how == 'id' else 'Connecticut tract code'})"] += 1
    if key == "exact match":
        sums["TractLOWI"] += lowi_v
        sums["C17002_008E"] += rec[1]
        sums["universe"] += rec[0] or 0
    if lowi_v > pop_v:
        over_pop += 1
        over_pop_exact += int(key == "exact match")

total = sum(status.values())
national = {
    "sram_tracts": total,
    "status_counts": dict(sorted(status.items())),
    "exact_matches": sum(v for k, v in status.items() if k.startswith("exact")),
    "mismatches": sum(v for k, v in status.items() if k.startswith("differs")),
    "connecticut_ambiguous_tract_codes": ct_ambiguous,
    "matched_sum_TractLOWI": int(sums["TractLOWI"]),
    "matched_sum_C17002_008E": int(sums["C17002_008E"]),
    "matched_poverty_universe": int(sums["universe"]),
    "matched_true_under_200pct": int(sums["universe"] - sums["C17002_008E"]),
    "matched_true_under_200pct_share_pct": round(100 * (sums["universe"] - sums["C17002_008E"]) / sums["universe"], 1),
    "tracts_TractLOWI_above_POP2020": over_pop,
    "of_which_exact_match": over_pop_exact,
}
out = {"county": county, "national": national}
write_json(out, RESULTS / "lowincome_field_check.json")
print(out)
