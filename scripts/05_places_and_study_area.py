"""Step 5. Attach place names and subregions to tracts, and summarise the study area.

Place of a tract = the 2020 Census place (city or CDP) containing the tract's 2020 center of
population. Places within a tract = places whose internal point lies inside the tract boundary.
Subregions are defined from the tract center of population:
  Channel Islands    latitude < 34.2
  South Coast        latitude < 34.5 (south of the Santa Ynez Mountains)
  Santa Maria Valley latitude >= 34.8, longitude < -120.0
  Cuyama Valley      latitude >= 34.8, longitude >= -120.0
  Lompoc Valley      34.5 <= latitude < 34.8, longitude < -120.3 (includes Vandenberg)
  Santa Ynez Valley  34.5 <= latitude < 34.8, longitude >= -120.3

Outputs: results/tract_places.csv, results/study_area_summary.json, results/places_06083.json
"""
import csv

import numpy as np

from common import (K_MAIN, NAMES, PLACES_ZIP, RESULTS, TRACT_BOUNDARIES, corrected_burdens, load_tracts,
                    point_in_rings, read_json, read_shapefile_from_zip, write_json)

T = load_tracts()
n, label, geoid, urban, pop = T["n"], T["label"], T["geoid"], T["urban"], T["pop"]
B, _ = corrected_burdens(T)


def subregion(lat, lon):
    if lat < 34.2:
        return "Channel Islands"
    if lat < 34.5:
        return "South Coast"
    if lat >= 34.8:
        return "Santa Maria Valley" if lon < -120.0 else "Cuyama Valley"
    return "Lompoc Valley" if lon < -120.3 else "Santa Ynez Valley"


recs, geoms = read_shapefile_from_zip(PLACES_ZIP, "tl_2020_06_place")
places = []
for r, g in zip(recs, geoms):
    x, y = float(r["INTPTLON"]), float(r["INTPTLAT"])
    if -120.8 < x < -119.4 and 34.0 < y < 35.2:
        places.append({"name": r["NAMELSAD"], "lon": x, "lat": y, "rings": g, "type": "city" if r["LSAD"] == "25" else "CDP"})

feats = read_json(TRACT_BOUNDARIES)["features"]
rings_by_tract = {}
for f in feats:
    geom = f["geometry"]
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    rings_by_tract[f["properties"]["GEOID"]] = [np.asarray(ring) for p in polys for ring in p]

rows = []
for i in range(n):
    center_place = [p["name"] for p in places if point_in_rings(T["lon"][i], T["lat"][i], p["rings"])]
    within = [p["name"] for p in places if point_in_rings(p["lon"], p["lat"], rings_by_tract[geoid[i]])]
    rows.append({"GEOID": geoid[i], "tract": label[i], "urban": int(urban[i]), "pop2020": int(pop[i]),
                 "subregion": subregion(T["lat"][i], T["lon"][i]),
                 "place_of_population_center": center_place[0] if center_place else "outside any place",
                 "places_within_tract": "; ".join(within)})
with open(RESULTS / "tract_places.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

# subregion summary
sub = np.array([r["subregion"] for r in rows])
summary = {"county": {"tracts": n, "pop2020": int(pop.sum()), "urban_tracts": int(urban.sum()),
                      "rural_tracts": int((urban == 0).sum()),
                      "rural_pop_share_pct": round(100 * pop[urban == 0].sum() / pop.sum(), 1),
                      "under200_share_of_universe_pct": round(100 * T["under200"].sum() / T["univ"].sum(), 1)},
           "subregions": {}}
for s in ["South Coast", "Santa Maria Valley", "Lompoc Valley", "Santa Ynez Valley", "Cuyama Valley", "Channel Islands"]:
    m = sub == s
    summary["subregions"][s] = {
        "tracts": int(m.sum()), "pop2020": int(pop[m].sum()), "pop_share_pct": round(100 * pop[m].sum() / pop.sum(), 1),
        "under200_share_of_universe_pct": round(100 * T["under200"][m].sum() / T["univ"][m].sum(), 1) if T["univ"][m].sum() else None,
        "corrected_burden_share_pct": {NAMES[e]: round(100 * B[m, e].sum() / B[:, e].sum(), 1) for e in range(6)}}
summary["rural_max_burden_share_pct"] = round(max(100 * B[urban == 0, e].sum() / B[:, e].sum() for e in range(6)), 1)

# tract details quoted in the text (share below 200% of poverty within the ACS poverty universe)
u_share = np.where(T["univ"] > 0, 100 * T["under200"] / np.where(T["univ"] > 0, T["univ"], 1), np.nan)
mfi = np.array([float(r["median_family_income"] or "nan") for r in T["rows"]])
summary["tract_details"] = {
    label[i]: {"place": rows[i]["place_of_population_center"], "places_within": rows[i]["places_within_tract"],
               "under200_share_of_universe_pct": round(float(u_share[i]), 1),
               "median_family_income": None if np.isnan(mfi[i]) else int(mfi[i]),
               "median_family_income_rank": int(1 + np.sum(np.nan_to_num(mfi, nan=-1) > mfi[i])) if not np.isnan(mfi[i]) else None}
    for i in range(n)}
main = read_json(RESULTS / "main_results.json")
dropped = main["published_vs_corrected"]["persistent_only_first"]
vals = [summary["tract_details"][t]["under200_share_of_universe_pct"] for t in dropped]
summary["published_persistent_dropped_after_correction"] = {
    "tracts": dropped, "n": len(dropped), "under200_share_range_pct": [min(vals), max(vals)],
    "places": [summary["tract_details"][t]["place"] for t in dropped]}
write_json(summary, RESULTS / "study_area_summary.json")

# label points for maps
write_json([{k: p[k] for k in ("name", "lon", "lat", "type")} for p in places], RESULTS / "places_06083.json")
for s, v in summary["subregions"].items():
    print(s, v["tracts"], v["pop2020"], v["pop_share_pct"], v["under200_share_of_universe_pct"])
