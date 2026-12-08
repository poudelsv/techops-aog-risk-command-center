-- Tail risk watch: tails combining open critical defects with
-- overdue maintenance. Added 2026-12-08: these are the tails most likely
-- to go AOG next, so they head the morning stand-up list.
SELECT d.tail_id, d.station_id,
  COUNT(*) AS open_critical_defects,
  SUM(CASE WHEN m.overdue = 'Yes' THEN 1 ELSE 0 END) AS overdue_records
FROM defects d
LEFT JOIN maintenance_records m ON m.tail_id = d.tail_id
WHERE d.severity = 'Critical' AND d.status = 'Open'
GROUP BY d.tail_id, d.station_id
HAVING overdue_records > 0
ORDER BY open_critical_defects DESC, overdue_records DESC;
