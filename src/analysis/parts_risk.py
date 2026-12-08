"""Parts risk: stock below reorder, weighted by lead time.

Added 2026-12-08: a part at 1 on hand with a 7-day lead time is a bigger
AOG risk than one at 3 on hand with next-day delivery. This ranks the
shortfall by the grounded hours it could cause. All inputs SYNTHETIC.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def parts_at_risk():
    parts = list(csv.DictReader(open(ROOT / "data/parts_inventory.csv")))
    out = []
    for p in parts:
        on_hand, reorder = int(p["on_hand"]), int(p["reorder_level"])
        if on_hand < reorder:
            out.append({"part_id": p["part_id"], "part_name": p["part_name"],
                        "station_id": p["station_id"], "on_hand": on_hand,
                        "reorder_level": reorder, "shortfall": reorder - on_hand,
                        "lead_time_days": int(p["lead_time_days"]),
                        "exposure_usd": (reorder - on_hand) * float(p["unit_cost_usd"])})
    return sorted(out, key=lambda x: (-x["lead_time_days"], -x["shortfall"]))


if __name__ == "__main__":
    for row in parts_at_risk():
        print(row)
