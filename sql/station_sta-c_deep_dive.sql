-- STA-C deep dive: AOG events, open defects and overdue work.
-- Added 2026-12-08.
SELECT 'aog' AS source, COUNT(*) AS records,
  ROUND(SUM(grounded_hours), 1) AS grounded_hours
FROM aog_events WHERE station_id = 'STA-C'
UNION ALL
SELECT 'open_defects', COUNT(*), NULL
FROM defects WHERE station_id = 'STA-C' AND status = 'Open'
UNION ALL
SELECT 'overdue_maintenance', COUNT(*), NULL
FROM maintenance_records WHERE station_id = 'STA-C' AND overdue = 'Yes';
