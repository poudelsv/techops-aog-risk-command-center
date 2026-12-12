-- Analysis queries (run against PostgreSQL, or SQLite with DATE as TEXT).
-- 1. AOG risk by station (uses analysis/station_risk.csv logic in SQL form)
SELECT base_station AS station_id, COUNT(*) AS tails_at_risk,
       SUM(CASE WHEN readiness_pct < 65 THEN 1 ELSE 0 END) AS low_readiness_tails
FROM fleet_readiness GROUP BY base_station ORDER BY low_readiness_tails DESC;

-- 2. AOG risk by fleet type: grounded hours + events
SELECT f.fleet_type, COUNT(*) AS aog_events,
       ROUND(SUM(a.grounded_hours), 1) AS total_grounded_hours,
       ROUND(AVG(a.grounded_hours), 1) AS avg_grounded_hours
FROM aog_events a JOIN fleet_readiness f ON f.tail_id = a.tail_id
GROUP BY f.fleet_type ORDER BY total_grounded_hours DESC;

-- 3. Risk by part: open defects whose required part is stocked out
SELECT d.required_part, COUNT(*) AS open_defects_blocked
FROM defects d JOIN parts_inventory p
  ON p.part_id = d.required_part AND p.station_id = d.station_id
WHERE d.status IN ('Open', 'In progress') AND p.on_hand = 0
GROUP BY d.required_part ORDER BY open_defects_blocked DESC;

-- 4. Blocker trends: AOG events by cause and month
SELECT cause, substr(event_date, 1, 7) AS month, COUNT(*) AS events,
       ROUND(SUM(grounded_hours), 1) AS grounded_hours
FROM aog_events GROUP BY cause, month ORDER BY month, events DESC;

-- 5. Stations with the most open critical defects
SELECT station_id, COUNT(*) AS open_critical_defects
FROM defects WHERE status IN ('Open', 'In progress') AND severity = 'Critical'
GROUP BY station_id ORDER BY open_critical_defects DESC;

-- 6. Overdue maintenance by station
SELECT station_id, COUNT(*) AS overdue_records
FROM maintenance_records WHERE overdue = 'Yes'
GROUP BY station_id ORDER BY overdue_records DESC;

-- 7. Parts below reorder level, by station
SELECT station_id, COUNT(*) AS parts_below_reorder
FROM parts_inventory WHERE on_hand < reorder_level
GROUP BY station_id ORDER BY parts_below_reorder DESC;
-- STA-J — AOG causes (added 2026-12-08)
-- STA-J: grounded hours by cause.
SELECT cause, COUNT(*) AS events,
  ROUND(SUM(grounded_hours), 1) AS grounded_hours
FROM aog_events WHERE station_id = 'STA-J'
GROUP BY cause ORDER BY grounded_hours DESC;
-- STA-H — tails affected (added 2026-12-10)
-- STA-H: tails affected by AOG events.
SELECT tail_id, COUNT(*) AS events,
  ROUND(SUM(grounded_hours), 1) AS grounded_hours
FROM aog_events WHERE station_id = 'STA-H'
GROUP BY tail_id ORDER BY grounded_hours DESC;
-- STA-L — monthly trend (added 2026-12-12)
-- STA-L: monthly AOG trend.
SELECT substr(event_date, 1, 7) AS month, COUNT(*) AS events,
  ROUND(SUM(grounded_hours), 1) AS grounded_hours
FROM aog_events WHERE station_id = 'STA-L'
GROUP BY month ORDER BY month;
