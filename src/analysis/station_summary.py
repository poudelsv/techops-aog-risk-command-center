"""Station summary: AOG hours, open criticals, overdue work per station.

Added 2026-12-08: one row per station for the morning brief, so the
stand-up can start from the worst station instead of the whole fleet.
All inputs are SYNTHETIC.
"""
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def station_summary():
    aog = list(csv.DictReader(open(ROOT / "data/aog_events.csv")))
    defects = list(csv.DictReader(open(ROOT / "data/defects.csv")))
    maint = list(csv.DictReader(open(ROOT / "data/maintenance_records.csv")))
    hours = defaultdict(float)
    for r in aog:
        hours[r["station_id"]] += float(r["grounded_hours"])
    crit = defaultdict(int)
    for d in defects:
        if d["severity"] == "Critical" and d["status"] == "Open":
            crit[d["station_id"]] += 1
    overdue = defaultdict(int)
    for m in maint:
        if m["overdue"] == "Yes":
            overdue[m["station_id"]] += 1
    stations = sorted(set(hours) | set(crit) | set(overdue))
    return [{"station_id": s, "grounded_hours": round(hours[s], 1),
             "open_critical_defects": crit[s], "overdue_records": overdue[s]}
            for s in stations]


if __name__ == "__main__":
    for row in station_summary():
        print(row)
