# Data sources

All raw inputs are public U.S. federal government data. They are stored in `data/raw/` exactly as
downloaded, so the analysis can be reproduced even if the source files are later revised. This matters
here because the report documents an error in one of them (see below).

| File | Source | Retrieved | SHA-256 |
|---|---|---|---|
| `raw/usda_ers/SRAM_2025.zip` | USDA Economic Research Service, Food Access Research Atlas, *2025 SNAP-authorized Retailer Access Map (SRAM) data*, initial release July 2026. https://www.ers.usda.gov/media/29395/2025-snap-authorized-retailer-access-map-sram-data.zip?v=66274 (listed on https://www.ers.usda.gov/data-products/food-access-research-atlas/download-the-data) | 8 Nov 2026 | `8e8ccda55aa478dd5907050249c28157d445568d242db8b5f85231b82c8afdbf` |
| `raw/census/acs2024_5yr_C17002_tracts_06083.json` | U.S. Census Bureau, American Community Survey 2020–2024 5-year estimates, table C17002 (Ratio of income to poverty level in the past 12 months), all census tracts in Santa Barbara County, CA. Downloaded from data.census.gov (table ACSDT5Y2024.C17002); API equivalent `https://api.census.gov/data/2024/acs/acs5?get=group(C17002)&ucgid=pseudo(0500000US06083$1400000)` | 15 Nov 2026 | `6d08725a6e68880fc49b20662ec303b1d318ed3fc4bcf8d57e4734428f779313` |
| `raw/census/acs2024_5yr_C17002_tracts_US.json` | As above, all census tracts in the United States; API equivalent `https://api.census.gov/data/2024/acs/acs5?get=group(C17002)&ucgid=pseudo(0100000US$1400000)` | 15 Nov 2026 | `9c4506653576895fc8f70d0ac0ca8b36c9bdb7675c4eee686c494a80a27501c2` |
| `raw/census/CenPop2020_Mean_TR06.txt` | U.S. Census Bureau, 2020 Census centers of population by census tract, California. https://www2.census.gov/geo/docs/reference/cenpop2020/tract/CenPop2020_Mean_TR06.txt | 8 Nov 2026 | `4b75deb0255ee501e41574edcbce1a8d777035130284e2ad4c046daa3e8f2726` |
| `raw/census/tract_boundaries_06083.geojson` | U.S. Census Bureau, TIGERweb Census 2020 map service, census tracts layer (`STATE='06' AND COUNTY='083'`), GeoJSON in WGS84. https://tigerweb.geo.census.gov/arcgis/rest/services/Census2020/tigerWMS_Census2020/MapServer/6 | 8 Nov 2026 | `5af1c6fa873a014e22a547b474a134ebc59424b3ce1e69e713ab08bdf74d903e` |
| `raw/census/tl_2020_06_place.zip` | U.S. Census Bureau, 2020 TIGER/Line shapefiles, places, California. https://www2.census.gov/geo/tiger/TIGER2020/PLACE/tl_2020_06_place.zip | 16 Nov 2026 | `ac6e5df9062d9768585e53cd93059b13e7377edf8e18a17b9ff56dad183e5fbd` |

To verify a file: `sha256sum data/raw/usda_ers/SRAM_2025.zip` (Linux/macOS/Git Bash) or
`Get-FileHash data\raw\usda_ers\SRAM_2025.zip` (PowerShell).

## Notes

- **The SRAM low-income field.** In `SRAM General Tract Characteristics Data.csv`, the variable
  `TractLOWI` is documented as the tract count of low-income residents (at or below 200 percent of the
  federal poverty threshold). In every comparable tract in the file it instead equals ACS table C17002,
  row 008 ("2.00 and over"), the count of residents at or above twice the poverty level.
  `scripts/02_check_lowincome_field.py` tests this for Santa Barbara County and for all 84,119 U.S.
  tracts. The fourteen tracts with a blank value are all in Suffolk County, New York.
- **Connecticut.** The 2020–2024 ACS identifies Connecticut tracts by planning region rather than by the
  2020 counties used in SRAM, so Connecticut tracts are matched on their six-digit tract code.
- **Tract boundaries.** The boundary file has 109 features; the extra one is the water-only tract 9900,
  which has no SRAM record and is not used.
- **Licensing.** Works of the U.S. federal government are not subject to copyright in the United States.
  Cite the agencies as above when reusing the data.
