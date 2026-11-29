"""Generate analysis/summary_report.md from the pipeline outputs (real numbers only)."""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(p):
    return list(csv.DictReader(open(ROOT / p)))


def main():
    risk = json.load(open(ROOT / "analysis/risk_model.json"))
    alerts = json.load(open(ROOT / "analysis/alerts.json"))
    aog = rows("data/aog_events.csv")
    defects = rows("data/defects.csv")
    stations = rows("data/stations.csv")
    station_risk = rows("analysis/station_risk.csv")
    scores = rows("analysis/risk_scores.csv")
    total_hours = round(sum(float(e["grounded_hours"]) for e in aog), 1)
    top_station = max(station_risk, key=lambda s: float(s["avg_risk_score"]))
    top_tail = max(scores, key=lambda s: float(s["risk_score"]))
    causes = {}
    for e in aog:
        causes[e["cause"]] = causes.get(e["cause"], 0) + 1
    top_cause = max(causes, key=causes.get)
    open_crit = sum(1 for d in defects if d["status"] in ("Open", "In progress") and d["severity"] == "Critical")
    report = f"""# TechOps AOG Risk Command Center — Summary Report (PROTOTYPE)

**Sample period:** Jan–Jun 2026 (synthetic data, seeded). **All data is SYNTHETIC** —
anonymised stations (Station A–L), tails (T-01–T-24), generic part numbers.
Not real airline internal data. This is a **prototype**, not a deployed system.

## Headline numbers

- **{len(stations)} stations, {len(scores)} tails scored.** Mean AOG risk score: **{risk['mean_risk_score']}/100**.
- **Risk bands:** {risk['high_risk_tails']} High, {risk['medium_risk_tails']} Medium, {risk['low_risk_tails']} Low.
- **Highest-risk tail: {top_tail['tail_id']}** (score {top_tail['risk_score']}, {top_tail['risk_band']}, base {top_tail['base_station']}, readiness {top_tail['readiness_pct']}%).
- **Highest-risk station: {top_station['station_id']}** (avg risk {top_station['avg_risk_score']}, {top_station['high_risk_tails']} high-risk tails).
- **AOG events: {len(aog)}**, totalling **{total_hours} grounded hours**. Most common cause: **{top_cause}** ({causes[top_cause]} events).
- **Open critical defects: {open_crit}** of {len(defects)} defects recorded.
- **Operational blockers: {alerts['total_alerts']}** ({alerts['high_severity']} High, {alerts['medium_severity']} Medium).

## Blocker breakdown

"""
    for k, v in alerts["by_type"].items():
        report += f"- **{k}:** {v}\n"
    report += """
## Risk method (transparent, auditable)

Weighted factors, weights sum to 1.0 — open critical defects 0.35, overdue
maintenance 0.25, parts stockout 0.20, low fleet readiness 0.10, recent AOG
history 0.10. Bands: High >= 60, Medium >= 35, Low < 35. This is a simple
weighted score built for this prototype; it is **not** a Palantir proprietary
formula and makes no such claim. Full method in `src/risk_model.py`.

## What the prototype shows

Risk concentrates where critical defects meet parts stockouts and overdue
maintenance — the blocker alerts name the exact tail, station, and part, so a
duty manager can act without digging through six separate systems. That
consolidation (one view across maintenance, defects, parts, stations, fleet
readiness, and AOG history) is the point of the command-center concept.

## Files

- `data/` — six synthetic CSV sources; `analysis/risk_scores.csv`,
  `analysis/station_risk.csv`, `analysis/alerts.csv` — pipeline outputs;
  `excel/TechOps_AOG_Risk_Command_Center.xlsx` — workbook;
  `powerbi/measures.dax`, `tableau/README.md` — dashboard definitions.
"""
    (ROOT / "analysis/summary_report.md").write_text(report)
    print("summary_report.md written")


if __name__ == "__main__":
    main()
