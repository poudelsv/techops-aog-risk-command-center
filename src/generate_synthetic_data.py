"""Generate SYNTHETIC sample data for the TechOps AOG Risk Command Center.
NOT real airline internal data. Seeded (7) so outputs are reproducible.
Stations are anonymised Station A..L; aircraft are Tail T-01..T-24;
part numbers are generic (PRT-###). Sample period: Jan-Jun 2026.
Sources modelled: maintenance records, aircraft defects, parts inventory,
station info, fleet readiness, AOG events (6 sources, 12 stations)."""
import csv, random
from pathlib import Path

random.seed(7)
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

STATIONS = [  # (station_id, region, hub_type, gates, maintenance_capability)
    ("STA-A", "Northeast", "Hub", 42, "Heavy"),
    ("STA-B", "Southeast", "Hub", 38, "Heavy"),
    ("STA-C", "Midwest", "Hub", 35, "Heavy"),
    ("STA-D", "Southwest", "Focus", 22, "Line"),
    ("STA-E", "West", "Hub", 40, "Heavy"),
    ("STA-F", "Midwest", "Spoke", 12, "Line"),
    ("STA-G", "Southeast", "Spoke", 10, "Line"),
    ("STA-H", "Northeast", "Focus", 18, "Line"),
    ("STA-I", "West", "Spoke", 9, "None"),
    ("STA-J", "Southwest", "Spoke", 11, "Line"),
    ("STA-K", "Midwest", "Focus", 16, "Line"),
    ("STA-L", "West", "Spoke", 8, "None"),
]
FLEET_TYPES = ["Narrowbody-A", "Narrowbody-B", "Widebody-A"]
DEFECT_TYPES = ["Hydraulic leak", "Avionics fault", "Engine vibration",
                "Landing-gear wear", "Cabin system fault", "Fuel system fault",
                "APU fault", "Structural crack check"]
PARTS = [("PRT-101", "Hydraulic pump"), ("PRT-102", "Avionics module"),
         ("PRT-103", "Engine sensor"), ("PRT-104", "Landing-gear actuator"),
         ("PRT-105", "Fuel valve"), ("PRT-106", "APU starter"),
         ("PRT-107", "Brake assembly"), ("PRT-108", "Cabin door seal")]
DEFECT_PART = {"Hydraulic leak": "PRT-101", "Avionics fault": "PRT-102",
               "Engine vibration": "PRT-103", "Landing-gear wear": "PRT-104",
               "Fuel system fault": "PRT-105", "APU fault": "PRT-106",
               "Cabin system fault": "PRT-108", "Structural crack check": "PRT-107"}
MAINT_TYPES = ["A-check", "B-check", "Line maintenance", "Component replacement",
               "Engine inspection", "Avionics update"]


def main():
    with open(DATA / "stations.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["station_id", "region", "hub_type", "gates", "maintenance_capability"])
        wr.writerows(STATIONS)

    tails = []
    with open(DATA / "fleet_readiness.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["tail_id", "fleet_type", "base_station", "readiness_pct",
                     "status", "cycles_since_check"])
        for i in range(1, 25):
            tail = f"T-{i:02d}"
            base = random.choice([s[0] for s in STATIONS])
            # skew a few tails low-readiness so risk concentrates realistically
            readiness = random.randint(55, 99) if random.random() < 0.2 else random.randint(82, 99)
            status = "AOG" if readiness < 65 else ("Available" if readiness >= 90 else "In maintenance")
            tails.append(tail)
            wr.writerow([tail, random.choice(FLEET_TYPES), base, readiness, status,
                         random.randint(20, 480)])

    maint = []
    for i in range(180):
        tail = random.choice(tails)
        mtype = random.choice(MAINT_TYPES)
        month, day = random.randint(1, 6), random.randint(1, 28)
        due_month = month + random.choice([0, 0, 1])
        overdue = "Yes" if (due_month <= 6 and random.random() < 0.18) else "No"
        maint.append([f"MNT-{3000 + i}", f"2026-{month:02d}-{day:02d}", tail, mtype,
                      random.choice([s[0] for s in STATIONS]),
                      "Completed" if overdue == "No" else random.choice(["Completed", "Deferred"]),
                      overdue, random.randint(2, 48)])
    with open(DATA / "maintenance_records.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["maintenance_id", "record_date", "tail_id", "maintenance_type",
                     "station_id", "status", "overdue", "hours_required"])
        wr.writerows(maint)

    defects = []
    for i in range(160):
        tail = random.choice(tails)
        dtype = random.choice(DEFECT_TYPES)
        # skew critical defects onto low-readiness tails
        sev = random.choices(["Critical", "Major", "Minor"], weights=[0.18, 0.42, 0.40])[0]
        defects.append([f"DEF-{4000 + i}", f"2026-{random.randint(1, 6):02d}-{random.randint(1, 28):02d}",
                        tail, dtype, sev, DEFECT_PART[dtype],
                        random.choice(["Open", "Open", "In progress", "Closed"]),
                        random.choice([s[0] for s in STATIONS])])
    with open(DATA / "defects.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["defect_id", "report_date", "tail_id", "defect_type", "severity",
                     "required_part", "status", "station_id"])
        wr.writerows(defects)

    with open(DATA / "parts_inventory.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["part_id", "part_name", "station_id", "on_hand", "reorder_level",
                     "lead_time_days", "unit_cost_usd"])
        for part_id, name in PARTS:
            for s in STATIONS:
                on_hand = random.randint(0, 6)
                wr.writerow([part_id, name, s[0], on_hand, random.randint(2, 4),
                             random.randint(1, 14), random.randint(800, 12000)])

    aog = []
    for i in range(36):
        tail = random.choice(tails)
        station = random.choice([s[0] for s in STATIONS])
        cause = random.choice(["Defect awaiting part", "Maintenance overrun",
                               "Defect awaiting maintenance slot", "Part stockout",
                               "Crew/ops constraint"])
        hours = round(random.gauss(26, 14), 1)
        hours = max(4.0, min(72.0, hours))
        aog.append([f"AOG-{5000 + i}", f"2026-{random.randint(1, 6):02d}-{random.randint(1, 28):02d}",
                    tail, station, cause, hours,
                    "Resolved" if random.random() < 0.85 else "Ongoing"])
    with open(DATA / "aog_events.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["aog_id", "event_date", "tail_id", "station_id", "cause",
                     "grounded_hours", "status"])
        wr.writerows(aog)
    print(f"generated {len(maint)} maintenance records, {len(defects)} defects, "
          f"{len(aog)} AOG events, 12 stations, 24 tails, 96 parts rows")


if __name__ == "__main__":
    main()
