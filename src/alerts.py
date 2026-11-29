"""Blocker detection: operational blockers that keep an aircraft on the ground.

A blocker is a concrete, actionable condition derived from the synthetic data:
  1. CRITICAL_DEFECT_PART_STOCKOUT — open critical defect whose required part
     is out of stock at the defect's station.
  2. OVERDUE_MAINTENANCE_AOG_TAIL — overdue maintenance on a tail that has
     already had an AOG event in the sample period.
  3. STATION_CONCENTRATION — a station with 3+ high-risk tails.
  4. PART_BELOW_REORDER_OPEN_DEMAND — a part below reorder level at a station
     where an open defect needs it.
Severity: High for types 1-2, Medium for 3-4. All inputs are SYNTHETIC.
"""
import csv, json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    defects = list(csv.DictReader(open(ROOT / "data/defects.csv")))
    maint = list(csv.DictReader(open(ROOT / "data/maintenance_records.csv")))
    parts = list(csv.DictReader(open(ROOT / "data/parts_inventory.csv")))
    aog = list(csv.DictReader(open(ROOT / "data/aog_events.csv")))
    scores = list(csv.DictReader(open(ROOT / "analysis/risk_scores.csv")))
    station_risk = list(csv.DictReader(open(ROOT / "analysis/station_risk.csv")))

    stock = {(r["part_id"], r["station_id"]): int(r["on_hand"]) for r in parts}
    reorder = {(r["part_id"], r["station_id"]): int(r["reorder_level"]) for r in parts}
    aog_tails = {e["tail_id"] for e in aog}
    alerts = []

    for d in defects:
        if d["status"] in ("Open", "In progress") and d["severity"] == "Critical":
            if stock.get((d["required_part"], d["station_id"]), 0) == 0:
                alerts.append({"alert_type": "CRITICAL_DEFECT_PART_STOCKOUT", "severity": "High",
                               "tail_id": d["tail_id"], "station_id": d["station_id"],
                               "detail": f"Open critical defect {d['defect_id']} ({d['defect_type']}) "
                                         f"needs {d['required_part']}, 0 on hand at {d['station_id']}"})
    for m in maint:
        if m["overdue"] == "Yes" and m["tail_id"] in aog_tails:
            alerts.append({"alert_type": "OVERDUE_MAINTENANCE_AOG_TAIL", "severity": "High",
                           "tail_id": m["tail_id"], "station_id": m["station_id"],
                           "detail": f"Overdue {m['maintenance_type']} ({m['maintenance_id']}) on tail "
                                     f"with prior AOG event(s)"})
    for s in station_risk:
        if int(s["high_risk_tails"]) >= 3:
            alerts.append({"alert_type": "STATION_CONCENTRATION", "severity": "Medium",
                           "tail_id": "", "station_id": s["station_id"],
                           "detail": f"{s['high_risk_tails']} high-risk tails at {s['station_id']} "
                                     f"(avg risk {s['avg_risk_score']})"})
    open_need = defaultdict(set)
    for d in defects:
        if d["status"] in ("Open", "In progress"):
            open_need[(d["required_part"], d["station_id"])].add(d["tail_id"])
    for (part, st), tails in sorted(open_need.items()):
        if stock.get((part, st), 0) < reorder.get((part, st), 0):
            alerts.append({"alert_type": "PART_BELOW_REORDER_OPEN_DEMAND", "severity": "Medium",
                           "tail_id": ";".join(sorted(tails)), "station_id": st,
                           "detail": f"{part} at {st}: {stock.get((part, st), 0)} on hand vs reorder "
                                     f"{reorder.get((part, st), 0)}, open defect demand from {len(tails)} tail(s)"})

    out = ROOT / "analysis"
    with open(out / "alerts.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=["alert_type", "severity", "tail_id", "station_id", "detail"])
        wr.writeheader(); wr.writerows(alerts)
    by_type = defaultdict(int)
    for a in alerts:
        by_type[a["alert_type"]] += 1
    summary = {"total_alerts": len(alerts),
               "high_severity": sum(1 for a in alerts if a["severity"] == "High"),
               "medium_severity": sum(1 for a in alerts if a["severity"] == "Medium"),
               "by_type": dict(sorted(by_type.items()))}
    (out / "alerts.json").write_text(json.dumps(summary, indent=2))
    print(f"alerts: {len(alerts)} total ({summary['high_severity']} high, "
          f"{summary['medium_severity']} medium)")


if __name__ == "__main__":
    main()
