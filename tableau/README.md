# Tableau

No `.twbx` is shipped (no fabricated packaged workbook). Build from the CSVs:

1. Connect to `data/aog_events.csv`, `data/defects.csv`, `data/parts_inventory.csv`,
   `data/fleet_readiness.csv`, `analysis/risk_scores.csv`, `analysis/station_risk.csv`,
   `analysis/alerts.csv`. Join on `tail_id` / `station_id` as appropriate.
2. Calculated fields:
   - `High Risk Tail` = `[Risk Band] = "High"`
   - `Stockout` = `[On Hand] = 0`
   - `Below Reorder` = `[On Hand] < [Reorder Level]`
   - `Open Critical` = `[Severity] = "Critical" AND [Status] IN ("Open", "In progress")`
   - `Grounded Hours per Event` = `SUM([Grounded Hours]) / COUNT([Aog Id])`
3. Dashboards: Risk by Station (bar, avg risk score), Tail Risk table (sorted by
   risk score), Blocker Alerts by type (bar), AOG grounded hours by cause (bar),
   Parts below reorder by station (bar).
