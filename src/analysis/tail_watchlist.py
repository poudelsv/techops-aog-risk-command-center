"""Tail watchlist builder.

Added 2026-12-08: tails flagged when open critical defects meet overdue
maintenance — the same combination the SQL watch query uses, as a
reusable module for the report generator. All inputs are SYNTHETIC.
"""
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def watchlist():
    defects = list(csv.DictReader(open(ROOT / "data/defects.csv")))
    maint = list(csv.DictReader(open(ROOT / "data/maintenance_records.csv")))
    overdue_tails = {m["tail_id"] for m in maint if m["overdue"] == "Yes"}
    crit = defaultdict(int)
    for d in defects:
        if d["severity"] == "Critical" and d["status"] == "Open":
            crit[d["tail_id"]] += 1
    return sorted(
        ({"tail_id": t, "open_critical_defects": n, "has_overdue": t in overdue_tails}
         for t, n in crit.items() if t in overdue_tails),
        key=lambda x: -x["open_critical_defects"])


if __name__ == "__main__":
    for row in watchlist():
        print(row)
