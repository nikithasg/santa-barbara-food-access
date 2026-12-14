"""Step 1. Build the Santa Barbara County tract table from the raw public files.

Inputs (data/raw):
  usda_ers/SRAM_2025.zip                      USDA ERS 2025 SNAP-authorized Retailer Access Map (national)
  census/acs2024_5yr_C17002_tracts_06083.json ACS 2020-2024 table C17002, county tracts
  census/CenPop2020_Mean_TR06.txt             2020 Census tract centers of population, California
Output:
  data/processed/tracts_06083.csv             one row per tract (108 tracts)
"""
import csv

from common import (ACS_COUNTY, CENPOP, COUNTY_FIPS, SPECS, TRACT_TABLE, read_acs_c17002, sram_rows,
                    tract_label, write_json, RESULTS)

GENERAL = "SRAM General Tract Characteristics Data.csv"
SD_FILE = "SRAM Straight Line Distance Data.csv"
DD_FILE = "SRAM Driving Distance Data.csv"


def county_rows(member):
    return {r["CensusTract20"].zfill(11): r for r in sram_rows(member) if r["CensusTract20"].zfill(11).startswith(COUNTY_FIPS)}


general = county_rows(GENERAL)
sd = county_rows(SD_FILE)
dd = county_rows(DD_FILE)
assert set(general) == set(sd) == set(dd), "tract sets differ between SRAM files"
by_method = {"SD": sd, "DD": dd}

acs = read_acs_c17002(ACS_COUNTY)
centers = {}
with open(CENPOP, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        g = r["STATEFP"] + r["COUNTYFP"] + r["TRACTCE"]
        if g.startswith(COUNTY_FIPS):
            centers[g] = (float(r["LATITUDE"]), float(r["LONGITUDE"]))

geoids = sorted(general)
missing_acs = [g for g in geoids if g not in acs]
missing_center = [g for g in geoids if g not in centers]
assert not missing_acs and not missing_center, (missing_acs, missing_center)

acs_vars = [f"C17002_00{j}{t}" for j in range(1, 9) for t in "EM"]
header = (["GEOID", "tract_label", "county", "urban", "pop2020", "group_quarters_flag", "pct_group_quarters",
           "low_income_tract_flag", "poverty_rate", "median_family_income", "TractLOWI"]
          + [f"lapop_{m}_{t}" for _, m, t, _ in SPECS]
          + [f"lalowi_published_{m}_{t}" for _, m, t, _ in SPECS]
          + [f"lila_{m}_{t}" for _, m, t, _ in SPECS]
          + acs_vars + ["center_lat", "center_lon"])

with open(TRACT_TABLE, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(header)
    for g in geoids:
        gr = general[g]
        row = [g, tract_label(g), gr["County20"], gr["Urban"], gr["POP2020"], gr["GroupQuartersFlag"], gr["PCTGQTRS"],
               gr["LowIncomeTracts"], gr["PovertyRate"], gr["MedianFamilyIncome"], gr["TractLOWI"]]
        row += [by_method[m][g][f"{m}_SRAM_LAPOP{t}"] for _, m, t, _ in SPECS]
        row += [by_method[m][g][f"{m}_SRAM_LALOWI{t}"] for _, m, t, _ in SPECS]
        row += [by_method[m][g][f"{m}_SRAM_LILATracts_{flag}"] for _, m, t, flag in SPECS]
        row += [("" if acs[g][v] != acs[g][v] else int(acs[g][v])) for v in acs_vars]
        row += list(centers[g])
        w.writerow(row)

summary = {"tracts": len(geoids), "urban": sum(general[g]["Urban"] == "1" for g in geoids),
           "rural": sum(general[g]["Urban"] == "0" for g in geoids),
           "population_2020": int(sum(float(general[g]["POP2020"]) for g in geoids)),
           "output": TRACT_TABLE.relative_to(TRACT_TABLE.parents[2]).as_posix()}
write_json(summary, RESULTS / "step1_tract_table_summary.json")
print(summary)
