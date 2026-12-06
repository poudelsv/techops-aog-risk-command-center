-- Overdue maintenance by type and station.
-- Added 2026-12-06: overdue work is a risk-model input, so this is the
-- feed that keeps the model honest.
SELECT maintenance_type, station_id, COUNT(*) AS overdue_records,
  ROUND(SUM(hours_required), 1) AS hours_required
FROM maintenance_records
WHERE overdue = 'Yes'
GROUP BY maintenance_type, station_id
ORDER BY overdue_records DESC;
