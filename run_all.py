"""Reproduce every result, figure and table, then rebuild the report.

Usage:  python run_all.py            (about four minutes)
        python run_all.py --no-report   (analysis and figures only)
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = [
    "scripts/01_build_tract_table.py",
    "scripts/02_check_lowincome_field.py",
    "scripts/03_main_analysis.py",
    "scripts/04_sensitivity_analysis.py",
    "scripts/05_places_and_study_area.py",
    "scripts/06_make_figures.py",
]
if "--no-report" not in sys.argv:
    STEPS += ["report/build_report.py", "report/check_numbers.py"]

for step in STEPS:
    print(f"\n=== {step}", flush=True)
    path = ROOT / step
    subprocess.run([sys.executable, path.name], cwd=path.parent, check=True)
print("\nAll steps completed.")
