-- Parts stockout risk: open defects whose required part is below
-- reorder level at the defect's station. Added 2026-12-04: a defect is
-- only as fixable as its part, so this joins defects to stock directly.
SELECT d.defect_id, d.tail_id, d.defect_type, d.required_part,
  p.station_id, p.on_hand, p.reorder_level, p.lead_time_days
FROM defects d
JOIN parts_inventory p
  ON p.part_id = d.required_part AND p.station_id = d.station_id
WHERE d.status = 'Open' AND p.on_hand < p.reorder_level
ORDER BY p.lead_time_days DESC;
