"""AOG risk scoring — TRANSPARENT weighted-factor model.

This is NOT a Palantir proprietary formula and does not claim to be one.
It is a simple, auditable weighted score built for this prototype from the
synthetic data, so any reviewer can reproduce every number from the CSVs.

Score per tail (0-100, higher = higher AOG risk), weights sum to 1.0:
  - open critical defects:  0.35  (count capped at 3, scaled /3)
  - overdue maintenance:    0.25  (1 if any overdue record, else 0)
  - parts stockout:         0.20  (1 if a required part for an open defect
                                   is out of stock at the defect's station)
  - low fleet readiness:    0.10  ((100 - readiness_pct) / 100)
  - recent AOG history:     0.10  (AOG events for the tail in the sample
                                   period, capped at 3, scaled /3)
Bands: High >= 60, Medium >= 35, Low < 35.
Station risk = mean tail score of tails based at / defective at that station
(we use the defect/maintenance station footprint: tails counted at the
station where their open defects or overdue work sit, else base station).
All inputs are SYNTHETIC.
"""
import csv, json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W = {"critical": 0.35, "overdue": 0.25, "stockout": 0.20, "readiness": 0.10, "history": 0.10}


def band(score):
    return "High" if score >= 60 else ("Medium" if score >= 35 else "Low")


def main():
    fleet = list(csv.DictReader(open(ROOT / "data/fleet_readiness.csv")))
    defects = list(csv.DictReader(open(ROOT / "data/defects.csv")))
    maint = list(csv.DictReader(open(ROOT / "data/maintenance_records.csv")))
    parts = list(csv.DictReader(open(ROOT / "data/parts_inventory.csv")))
    aog = list(csv.DictReader(open(ROOT / "data/aog_events.csv")))

    stock = {(r["part_id"], r["station_id"]): int(r["on_hand"]) for r in parts}
    open_def = defaultdict(list)
    for d in defects:
        if d["status"] in ("Open", "In progress"):
            open_def[d["tail_id"]].append(d)
    overdue_tails = {m["tail_id"] for m in maint if m["overdue"] == "Yes"}
    aog_count = defaultdict(int)
    for e in aog:
        aog_count[e["tail_id"]] += 1

    scores = []
    for t in fleet:
        tail = t["tail_id"]
        crit = sum(1 for d in open_def[tail] if d["severity"] == "Critical")
        stockout = 0
        for d in open_def[tail]:
            if stock.get((d["required_part"], d["station_id"]), 0) == 0:
                stockout = 1
                break
        readiness = float(t["readiness_pct"])
        f = {
            "critical": min(crit, 3) / 3,
            "overdue": 1.0 if tail in overdue_tails else 0.0,
            "stockout": float(stockout),
            "readiness": (100 - readiness) / 100,
            "history": min(aog_count[tail], 3) / 3,
        }
        score = round(100 * sum(W[k] * f[k] for k in W), 1)
        scores.append({
            "tail_id": tail, "fleet_type": t["fleet_type"], "base_station": t["base_station"],
            "readiness_pct": readiness, "open_critical_defects": crit,
            "open_defects": len(open_def[tail]),
            "overdue_maintenance": "Yes" if tail in overdue_tails else "No",
            "parts_stockout": stockout, "aog_events": aog_count[tail],
            "risk_score": score, "risk_band": band(score),
        })

    # station risk: average tail score, tails mapped to stations where their
    # open defects sit (fallback: base station)
    station_tails = defaultdict(set)
    for s in scores:
        station_tails[s["base_station"]].add(s["tail_id"])
    for d in defects:
        if d["status"] in ("Open", "In progress"):
            station_tails[d["station_id"]].add(d["tail_id"])
    by_tail = {s["tail_id"]: s for s in scores}
    station_risk = []
    for st in sorted(station_tails):
        ts = [by_tail[t] for t in station_tails[st] if t in by_tail]
        avg = round(sum(x["risk_score"] for x in ts) / len(ts), 1) if ts else 0.0
        station_risk.append({
            "station_id": st, "tails_at_risk": len(ts),
            "high_risk_tails": sum(1 for x in ts if x["risk_band"] == "High"),
            "avg_risk_score": avg, "risk_band": band(avg),
        })

    out_dir = ROOT / "analysis"
    out_dir.mkdir(exist_ok=True)
    with open(out_dir / "risk_scores.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(scores[0].keys()))
        wr.writeheader(); wr.writerows(scores)
    with open(out_dir / "station_risk.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(station_risk[0].keys()))
        wr.writeheader(); wr.writerows(station_risk)
    summary = {
        "tails_scored": len(scores),
        "high_risk_tails": sum(1 for s in scores if s["risk_band"] == "High"),
        "medium_risk_tails": sum(1 for s in scores if s["risk_band"] == "Medium"),
        "low_risk_tails": sum(1 for s in scores if s["risk_band"] == "Low"),
        "mean_risk_score": round(sum(s["risk_score"] for s in scores) / len(scores), 1),
        "highest_risk_tail": max(scores, key=lambda s: s["risk_score"])["tail_id"],
        "highest_station": max(station_risk, key=lambda s: s["avg_risk_score"])["station_id"],
        "weights": W,
        "method": "transparent weighted factors (see module docstring); not a Palantir formula",
    }
    (out_dir / "risk_model.json").write_text(json.dumps(summary, indent=2))
    print(f"scored {len(scores)} tails: {summary['high_risk_tails']} high, "
          f"{summary['medium_risk_tails']} medium, {summary['low_risk_tails']} low; "
          f"mean={summary['mean_risk_score']}")


if __name__ == "__main__":
    main()


def score_breakdown(tail_id, defects, maintenance, parts, readiness, aog_history):
    """Per-factor contribution to a tail's score, for explainability.

    Returns the five factor values (0-1 each) and the weighted score,
    so a reviewer can see *why* a tail scored High instead of just the
    number. Factor definitions match the module docstring weights.
    """
    crit = min(3, sum(1 for d in defects
                      if d["tail_id"] == tail_id and d["severity"] == "Critical"
                      and d["status"] == "Open")) / 3
    overdue = 1.0 if any(m["tail_id"] == tail_id and m["overdue"] == "Yes"
                         for m in maintenance) else 0.0
    stockout = 0.0
    for d in defects:
        if d["tail_id"] != tail_id or d["status"] != "Open":
            continue
        p = next((x for x in parts if x["part_id"] == d.get("required_part")
                  and x["station_id"] == d["station_id"]), None)
        if p is not None and int(p["on_hand"]) <= 0:
            stockout = 1.0
    readiness_factor = (100 - float(readiness.get(tail_id, 100))) / 100
    history = min(3, aog_history.get(tail_id, 0)) / 3
    factors = {"critical": crit, "overdue": overdue, "stockout": stockout,
               "readiness": readiness_factor, "history": history}
    score = round(100 * sum(W[k] * v for k, v in factors.items()), 1)
    return {"tail_id": tail_id, "factors": factors,
            "score": score, "band": band(score)}
