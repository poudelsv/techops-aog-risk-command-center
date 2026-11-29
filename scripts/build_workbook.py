"""Build excel/TechOps_AOG_Risk_Command_Center.xlsx from analysis outputs (openpyxl)."""
import csv, json
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font

ROOT = Path(__file__).resolve().parents[1]


wb = Workbook()
ws = wb.active
ws.title = "Risk by Station"
ws.append(["Station", "Tails at risk", "High-risk tails", "Avg risk score", "Risk band"])
for r in csv.DictReader(open(ROOT / "analysis/station_risk.csv")):
    ws.append([r["station_id"], int(r["tails_at_risk"]), int(r["high_risk_tails"]),
               float(r["avg_risk_score"]), r["risk_band"]])
for c in ws[1]:
    c.font = Font(bold=True)

ws2 = wb.create_sheet("Tail Risk Scores")
ws2.append(["Tail", "Fleet type", "Base station", "Readiness %", "Open critical",
            "Open defects", "Overdue maint.", "Parts stockout", "AOG events",
            "Risk score", "Risk band"])
for r in csv.DictReader(open(ROOT / "analysis/risk_scores.csv")):
    ws2.append([r["tail_id"], r["fleet_type"], r["base_station"], float(r["readiness_pct"]),
                int(r["open_critical_defects"]), int(r["open_defects"]),
                r["overdue_maintenance"], int(r["parts_stockout"]), int(r["aog_events"]),
                float(r["risk_score"]), r["risk_band"]])
for c in ws2[1]:
    c.font = Font(bold=True)

ws3 = wb.create_sheet("Blocker Alerts")
ws3.append(["Alert type", "Severity", "Tail(s)", "Station", "Detail"])
for r in csv.DictReader(open(ROOT / "analysis/alerts.csv")):
    ws3.append([r["alert_type"], r["severity"], r["tail_id"], r["station_id"], r["detail"]])
for c in ws3[1]:
    c.font = Font(bold=True)

ws4 = wb.create_sheet("Parts Stockouts")
ws4.append(["Part", "Part name", "Station", "On hand", "Reorder level", "Lead time (days)"])
n = 0
for r in csv.DictReader(open(ROOT / "data/parts_inventory.csv")):
    if int(r["on_hand"]) < int(r["reorder_level"]):
        ws4.append([r["part_id"], r["part_name"], r["station_id"], int(r["on_hand"]),
                    int(r["reorder_level"]), int(r["lead_time_days"])])
        n += 1
for c in ws4[1]:
    c.font = Font(bold=True)

model = json.load(open(ROOT / "analysis/risk_model.json"))
ws4.append([])
ws4.append(["Parts rows below reorder level", n])
ws4.append(["Mean tail risk score", model["mean_risk_score"]])
ws4.append(["High-risk tails", model["high_risk_tails"]])
wb.save(ROOT / "excel/TechOps_AOG_Risk_Command_Center.xlsx")
print("workbook written")
