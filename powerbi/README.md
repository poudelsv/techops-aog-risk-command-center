# Power BI

Build the model from the CSVs in `data/` plus `analysis/risk_scores.csv`,
`analysis/station_risk.csv`, and `analysis/alerts.csv` (no `.pbix` is shipped —
the file would be a binary export; the measures below are the definition).

Relationships:
- `risk_scores[tail_id]` → `fleet_readiness[tail_id]`
- `defects[tail_id]` → `fleet_readiness[tail_id]`
- `aog_events[tail_id]` → `fleet_readiness[tail_id]`
- `parts_inventory[station_id]` → `stations[station_id]`

Measures: see `measures.dax`.

Suggested pages:
1. **Command Center** — mean risk score, high-risk tail count, total grounded hours, high-severity blockers (cards); risk by station (bar).
2. **Fleet Risk** — tail risk table sorted by score, with readiness and open critical defects.
3. **Blockers & Parts** — alert counts by type, parts below reorder by station.
