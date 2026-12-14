# Food-access definitions and geographic priorities in Santa Barbara County, California

Data, code, and report for **"Robust to What? Food-Access Definitions, Compromise Priority Lists, and
Rural Exclusion in Santa Barbara County, California."**

The study compares the six tract-level food-access definitions in the USDA's 2025 SNAP-authorized
Retailer Access Map (straight-line and driving distance, each at three urban/rural distance thresholds)
for the 108 census tracts of Santa Barbara County. It asks how much the choice of definition changes
which tracts are prioritized, and builds a compromise priority list that minimizes the largest shortfall
across definitions (minimax relative regret).

## Main findings

- **The published low-income field is inverted.** The SRAM variable `TractLOWI`, documented as the number
  of low-income residents, equals the ACS count of residents *at or above* 200 percent of the poverty
  threshold in all 108 county tracts and in 84,105 of 84,119 U.S. tracts (no mismatches; the remaining
  14 are blank). All results here use a correction rebuilt from ACS table C17002.
- With corrected counts, a list of 27 priority tracts built under one definition misses up to
  **47.9 percent** of the low-income, low-access population attainable under another, and only **8**
  tracts are on all six lists.
- A compromise list limits the worst shortfall to **11.3 percent**, against **27.6 percent** for the best
  single-definition list. The advantage holds in 98.6 percent of 500 simulations of ACS sampling error,
  but list membership does not: only **9** tracts are selected in at least 95 percent of draws.
- Every count-based compromise list of 27 tracts is entirely urban. The federal rural thresholds give rural tracts at
  most 4.0 percent of any definition's burden.

## Repository layout

```
report/
  Santa_Barbara_Food_Access_Report.docx   the report (Word)
  Santa_Barbara_Food_Access_Report.pdf    the report (PDF)
  report.md                               report text (tables and figures are inserted by the builder)
  build_report.py                         builds the .docx; every table is filled from results/
  check_numbers.py                        confirms that numbers quoted in the text match results/
  export_pdf.ps1                          optional: .docx -> .pdf with Microsoft Word (Windows)
data/
  raw/          original downloads (USDA ERS and U.S. Census Bureau); see data/SOURCES.md
  processed/    tracts_06083.csv, the county tract table built by step 1
  SOURCES.md    URLs, retrieval dates and SHA-256 checksums for every raw file
scripts/
  common.py                       shared constants, loaders, selection and optimization helpers
  01_build_tract_table.py         extract the 108 county tracts; join ACS C17002 and tract centers
  02_check_lowincome_field.py     test TractLOWI against ACS C17002 (county and national)
  03_main_analysis.py             burdens, priority lists, shortfall matrix, compromise lists
  04_sensitivity_analysis.py      list size, rate-based, reduced universe, leave-one-out,
                                  near-optimal alternatives, 500-draw uncertainty analysis
  05_places_and_study_area.py     place names, subregions, study-area summary
  06_make_figures.py              Figures 1-4 (PNG at 600 dpi and SVG)
results/        all numerical outputs (JSON and CSV)
figures/        Figures 1-4
run_all.py      runs every step in order
```

## Reproducing the results

Requires Python 3.11 or later.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python run_all.py
```

`run_all.py` rebuilds the tract table from the raw downloads, reruns every analysis, redraws the figures,
rebuilds the Word report, and checks the numbers quoted in the text (about four minutes; the uncertainty
analysis takes most of it). Use `python run_all.py --no-report` to skip the report. To refresh the PDF,
open the .docx in Word and use File > Save As > PDF, or on Windows run
`powershell -ExecutionPolicy Bypass -File report\export_pdf.ps1` (Word automation can be slow to start;
rerun it if it stalls).

The uncertainty analysis uses a fixed random seed (20261115). The optimization models are solved
exactly with HiGHS through `scipy.optimize.milp`. Results were produced with the versions pinned in
`requirements.txt`.

## Key outputs

| File | Contents |
|---|---|
| `results/lowincome_field_check.json` | County and national comparison of `TractLOWI` with ACS C17002 |
| `results/main_results.json` | Totals, lists, shortfall matrix and compromise lists under the published field and both corrections |
| `results/tract_burdens.csv` | Per tract: ACS counts, correction shares, published and corrected burdens, list membership |
| `results/shortfall_matrix_k27.csv` | The 7 x 6 shortfall matrix (Figure 3) |
| `results/sensitivity_results.json` | All sensitivity and uncertainty results |
| `results/inclusion_frequency.csv` | Per tract, the share of uncertainty draws in which it is on the compromise list |
| `results/tract_places.csv` | Per tract, place of population center, places within the tract, subregion |
| `results/study_area_summary.json` | Subregion and county summaries |

## Correction rule

For tract *i* and definition *s*, with *A* the published low-access population, *U* the ACS count below
200 percent of poverty (C17002 rows 002-007) and *P* the 2020 population:

    B_i(s) = round( A_i(s) * min(1, U_i / P_i) )

This mirrors USDA's proportional allocation and replaces only the faulty count. An alternative that
divides by the ACS poverty universe (C17002 row 001) is reported as a sensitivity check.

## License

Code: MIT License (see `LICENSE`). Data: public U.S. federal government data; see `data/SOURCES.md`.
