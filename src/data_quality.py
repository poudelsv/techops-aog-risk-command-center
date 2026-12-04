"""Data quality checks for AOG, defect, maintenance and parts tables.

Added 2026-12-04: run before the pipeline so bad rows fail loudly instead
of silently skewing risk scores. Checks: negative grounded hours,
orphan defects (tail not in fleet file), parts with negative stock,
maintenance rows referencing unknown tails. All inputs are SYNTHETIC.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_checks():
    fleet = list(csv.DictReader(open(ROOT / "data/fleet_readiness.csv")))
    tails = {r["tail_id"] for r in fleet}
    issues = []
    for r in csv.DictReader(open(ROOT / "data/aog_events.csv")):
        if float(r["grounded_hours"]) < 0:
            issues.append(f"negative grounded hours {r['aog_id']}")
        if r["tail_id"] not in tails:
            issues.append(f"unknown tail {r['aog_id']}")
    for d in csv.DictReader(open(ROOT / "data/defects.csv")):
        if d["tail_id"] not in tails:
            issues.append(f"unknown tail {d['defect_id']}")
    for p in csv.DictReader(open(ROOT / "data/parts_inventory.csv")):
        if int(p["on_hand"]) < 0:
            issues.append(f"negative stock {p['part_id']}")
    for m in csv.DictReader(open(ROOT / "data/maintenance_records.csv")):
        if m["tail_id"] not in tails:
            issues.append(f"unknown tail {m['maintenance_id']}")
    return issues


if __name__ == "__main__":
    found = run_checks()
    print(f"{len(found)} data quality issues" if found else "all data quality checks passed")
    for i in found:
        print(" -", i)
