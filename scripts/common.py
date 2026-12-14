"""Shared paths, constants and helper functions for the analysis scripts."""
import csv
import json
import struct
import zipfile
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
for _d in (PROCESSED, RESULTS, FIGURES):
    _d.mkdir(parents=True, exist_ok=True)

SRAM_ZIP = RAW / "usda_ers" / "SRAM_2025.zip"
ACS_COUNTY = RAW / "census" / "acs2024_5yr_C17002_tracts_06083.json"
ACS_US = RAW / "census" / "acs2024_5yr_C17002_tracts_US.json"
CENPOP = RAW / "census" / "CenPop2020_Mean_TR06.txt"
TRACT_BOUNDARIES = RAW / "census" / "tract_boundaries_06083.geojson"
PLACES_ZIP = RAW / "census" / "tl_2020_06_place.zip"
TRACT_TABLE = PROCESSED / "tracts_06083.csv"

COUNTY_FIPS = "06083"

# The six published definitions: (label, distance method, urban/rural threshold suffix)
SPECS = [
    ("SD 1/10", "SD", "1_10", "1And10"),
    ("DD 1/10", "DD", "1_10", "1And10"),
    ("SD 0.5/10", "SD", "05_10", "halfAnd10"),
    ("DD 0.5/10", "DD", "05_10", "halfAnd10"),
    ("SD 1/20", "SD", "1_20", "1And20"),
    ("DD 1/20", "DD", "1_20", "1And20"),
]
NAMES = [s[0] for s in SPECS]
KS = [10, 20, 27, 40]
K_MAIN = 27


def write_json(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def tract_label(geoid):
    """'06083002011' -> '20.11'; '06083000700' -> '7'."""
    code = geoid[-6:]
    base, suffix = str(int(code[:4])), code[4:]
    return base if suffix == "00" else f"{base}.{suffix}"


def read_acs_c17002(path):
    """Return {GEOID(11): {variable: value}} for an ACS C17002 download from data.census.gov."""
    data = read_json(path)["response"]["data"]
    header = data[0]
    out = {}
    for rec in data[1:]:
        d = dict(zip(header, rec))
        vals = {}
        for k in header:
            if k.startswith("C17002_") and k[-1] in "EM" and not k.endswith("A"):
                v = d[k]
                vals[k] = float(v) if v not in (None, "") else np.nan
        vals["NAME"] = d["NAME"]
        out[d["GEO_ID"][-11:]] = vals
    return out


def sram_rows(member):
    """Yield the rows of one CSV inside the USDA SRAM zip as dicts (Latin-1 encoded)."""
    import io
    with zipfile.ZipFile(SRAM_ZIP) as z:
        with z.open(member) as fh:
            reader = csv.DictReader(io.TextIOWrapper(fh, encoding="latin-1"))
            for row in reader:
                yield {k.lstrip("﻿"): v for k, v in row.items()}


def load_tracts():
    """Load the processed tract table, sorted by GEOID, as a dict of numpy arrays plus the raw rows."""
    rows = list(csv.DictReader(open(TRACT_TABLE, encoding="utf-8")))
    rows.sort(key=lambda r: r["GEOID"])
    num = lambda r, c: float(r[c]) if r[c] not in ("", None) else 0.0
    T = {
        "rows": rows,
        "n": len(rows),
        "geoid": [r["GEOID"] for r in rows],
        "label": [r["tract_label"] for r in rows],
        "urban": np.array([int(r["urban"]) for r in rows]),
        "pop": np.array([num(r, "pop2020") for r in rows]),
        "gq_flag": np.array([int(r["group_quarters_flag"] or 0) for r in rows]),
        "tract_lowi": np.array([num(r, "TractLOWI") for r in rows]),
        "univ": np.array([num(r, "C17002_001E") for r in rows]),
        "over200": np.array([num(r, "C17002_008E") for r in rows]),
        "lapop": np.array([[num(r, f"lapop_{s[1]}_{s[2]}") for s in SPECS] for r in rows]),
        "B_pub": np.rint(np.array([[num(r, f"lalowi_published_{s[1]}_{s[2]}") for s in SPECS] for r in rows])).astype(int),
        "lila": np.array([[int(num(r, f"lila_{s[1]}_{s[2]}")) for s in SPECS] for r in rows]),
        "lat": np.array([num(r, "center_lat") for r in rows]),
        "lon": np.array([num(r, "center_lon") for r in rows]),
    }
    T["under200"] = T["univ"] - T["over200"]
    return T


def corrected_burdens(T, under200=None, rule="primary"):
    """Low-income, low-access burden rebuilt from the ACS under-200%-of-poverty count.

    primary:  B = round(LAPOP x min(1, U / POP2020))   (USDA's proportional allocation, corrected count)
    universe: B = round(LAPOP x U / poverty universe)  (sensitivity check)
    """
    u = T["under200"] if under200 is None else under200
    pop, univ = T["pop"], T["univ"]
    if rule == "primary":
        share = np.where(pop > 0, np.minimum(1.0, u / np.where(pop > 0, pop, 1)), 0.0)
    else:
        share = np.where(univ > 0, u / np.where(univ > 0, univ, 1), 0.0)
    return np.rint(T["lapop"] * share[:, None]).astype(int), share


# ---------- selection and shortfall ----------
def topk(values, k, ids):
    """Indices of the k largest values; ties broken by ascending identifier."""
    return sorted(range(len(values)), key=lambda i: (-values[i], ids[i]))[:k]


def attainable(B, e, k):
    return np.sort(B[:, e])[::-1][:k].sum()


def shortfall(B, S, e, k):
    """Percentage of the attainable burden under definition e that list S misses."""
    O = attainable(B, e, k)
    return 100.0 * (O - B[list(S), e].sum()) / O


def solve_minimax(B, k, specs=range(6), exclude=(), fix_z=None, minimise_overlap_with=None):
    """Exact minimax relative-regret selection of k tracts (HiGHS via scipy.optimize.milp).

    Default: minimise the largest shortfall over the definitions in `specs`.
    exclude: lists that may not be returned again (each adds a no-good cut).
    fix_z + minimise_overlap_with: find the list sharing the fewest tracts with a reference list
    while keeping the worst shortfall at or below fix_z.
    Returns (sorted list of indices, worst shortfall over all six definitions).
    """
    m = B.shape[0]
    O = np.array([attainable(B, e, k) for e in range(6)], dtype=float)
    A = [np.r_[np.ones(m), 0]]
    lo, hi = [k], [k]
    for e in specs:
        A.append(np.r_[100.0 * B[:, e] / O[e], 1])
        lo.append(100)
        hi.append(np.inf)
    for S in exclude:
        row = np.zeros(m + 1)
        row[list(S)] = 1
        A.append(row)
        lo.append(-np.inf)
        hi.append(k - 1)
    c = np.zeros(m + 1)
    zub = 100.0
    if minimise_overlap_with is None:
        c[-1] = 1
    else:
        c[list(minimise_overlap_with)] = 1
        zub = fix_z
    res = milp(c, constraints=LinearConstraint(np.array(A), lo, hi), integrality=np.r_[np.ones(m), 0],
               bounds=Bounds(np.zeros(m + 1), np.r_[np.ones(m), zub]), options={"mip_rel_gap": 0.0})
    assert res.status == 0, res.message
    S = sorted(i for i in range(m) if res.x[i] > 0.5)
    return S, max(shortfall(B, S, e, k) for e in range(6))


# ---------- minimal shapefile reader (polygons + dBASE attributes) ----------
def read_shapefile_from_zip(zpath, stem):
    """Read polygon geometries and attributes from a zipped ESRI shapefile without extra libraries."""
    with zipfile.ZipFile(zpath) as z:
        shp = z.read(stem + ".shp")
        dbf = z.read(stem + ".dbf")
    # attributes
    nrec, hlen, rlen = struct.unpack("<xxxxIHH", dbf[:12])
    fields = []
    pos = 32
    while dbf[pos] != 0x0D:
        name = dbf[pos:pos + 11].split(b"\x00")[0].decode("latin-1")
        flen = dbf[pos + 16]
        fields.append((name, flen))
        pos += 32
    records = []
    for r in range(nrec):
        off = hlen + r * rlen + 1
        rec = {}
        for name, flen in fields:
            rec[name] = dbf[off:off + flen].decode("latin-1").strip()
            off += flen
        records.append(rec)
    # geometries
    geoms = []
    pos = 100
    while pos < len(shp):
        _, clen = struct.unpack(">ii", shp[pos:pos + 8])
        body = shp[pos + 8:pos + 8 + clen * 2]
        stype = struct.unpack("<i", body[:4])[0]
        if stype in (5, 15, 25):
            nparts, npts = struct.unpack("<ii", body[36:44])
            parts = struct.unpack(f"<{nparts}i", body[44:44 + 4 * nparts])
            p0 = 44 + 4 * nparts
            pts = np.frombuffer(body[p0:p0 + 16 * npts], dtype="<f8").reshape(npts, 2)
            bounds = list(parts) + [npts]
            geoms.append([pts[bounds[j]:bounds[j + 1]] for j in range(nparts)])
        else:
            geoms.append([])
        pos += 8 + clen * 2
    return records, geoms


def point_in_rings(x, y, rings):
    """Even-odd rule over all rings (handles holes and multipart polygons)."""
    inside = False
    for ring in rings:
        xs, ys = ring[:, 0], ring[:, 1]
        xj, yj = np.roll(xs, 1), np.roll(ys, 1)
        cross = ((ys > y) != (yj > y)) & (x < (xj - xs) * (y - ys) / np.where(yj - ys == 0, 1e-300, yj - ys) + xs)
        inside ^= bool(np.count_nonzero(cross) % 2)
    return inside
