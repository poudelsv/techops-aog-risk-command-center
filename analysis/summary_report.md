# TechOps AOG Risk Command Center — Summary Report (PROTOTYPE)

**Sample period:** Jan–Jun 2026 (synthetic data, seeded). **All data is SYNTHETIC** —
anonymised stations (Station A–L), tails (T-01–T-24), generic part numbers.
Not real airline internal data. This is a **prototype**, not a deployed system.

## Headline numbers

- **12 stations, 24 tails scored.** Mean AOG risk score: **45.0/100**.
- **Risk bands:** 8 High, 7 Medium, 9 Low.
- **Highest-risk tail: T-07** (score 78.1, High, base STA-G, readiness 69.0%).
- **Highest-risk station: STA-A** (avg risk 58.2, 6 high-risk tails).
- **AOG events: 36**, totalling **999.4 grounded hours**. Most common cause: **Maintenance overrun** (13 events).
- **Open critical defects: 21** of 160 defects recorded.
- **Operational blockers: 74** (27 High, 47 Medium).

## Blocker breakdown

- **CRITICAL_DEFECT_PART_STOCKOUT:** 4
- **OVERDUE_MAINTENANCE_AOG_TAIL:** 23
- **PART_BELOW_REORDER_OPEN_DEMAND:** 37
- **STATION_CONCENTRATION:** 10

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
