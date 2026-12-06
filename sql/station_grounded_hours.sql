-- Grounded hours by station and cause.
-- Added 2026-12-06: shows whether a station's AOG hours come from one
-- cause (fixable) or spread across causes (systemic).
SELECT station_id, cause, COUNT(*) AS events,
  ROUND(SUM(grounded_hours), 1) AS grounded_hours
FROM aog_events
GROUP BY station_id, cause
ORDER BY grounded_hours DESC;
