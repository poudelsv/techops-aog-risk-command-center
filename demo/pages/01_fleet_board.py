"""Fleet risk board: every tail scored, ranked by risk band.

All numbers are computed from the CSVs passed in ctx. The scoring is the
same transparent weighted model as src/risk_model.py (critical defects
0.35, overdue maintenance 0.25, parts stockout 0.20, readiness 0.10,
recent AOG history 0.10; High >= 60, Medium >= 35, Low < 35), reworked
here in pandas so the demo page is self-contained.
"""
import pandas as pd
import streamlit as st

TITLE = "Fleet risk board"

WEIGHTS = {"critical": 0.35, "overdue": 0.25, "stockout": 0.20,
           "readiness": 0.10, "history": 0.10}


def band(score):
    return "High" if score >= 60 else ("Medium" if score >= 35 else "Low")


def score_fleet(ctx):
    fleet = ctx["fleet"]
    defects = ctx["defects"]
    maint = ctx["maintenance"]
    parts = ctx["parts"]
    aog = ctx["aog"]
    stock = {(r.part_id, r.station_id): r.on_hand for r in parts.itertuples()}
    open_def = defects[defects["status"].isin(["Open", "In progress"])]
    overdue_tails = set(maint.loc[maint["overdue"] == "Yes", "tail_id"])
    aog_count = aog.groupby("tail_id").size().to_dict()
    rows = []
    for t in fleet.itertuples():
        d = open_def[open_def["tail_id"] == t.tail_id]
        crit = int((d["severity"] == "Critical").sum())
        stockout = 0
        for r in d.itertuples():
            if stock.get((r.required_part, r.station_id), 0) == 0:
                stockout = 1
                break
        factors = {
            "critical": min(crit, 3) / 3,
            "overdue": 1.0 if t.tail_id in overdue_tails else 0.0,
            "stockout": float(stockout),
            "readiness": (100 - float(t.readiness_pct)) / 100,
            "history": min(aog_count.get(t.tail_id, 0), 3) / 3,
        }
        score = round(100 * sum(WEIGHTS[k] * factors[k] for k in WEIGHTS), 1)
        rows.append({
            "tail_id": t.tail_id, "fleet_type": t.fleet_type,
            "base_station": t.base_station, "readiness_pct": t.readiness_pct,
            "open_critical_defects": crit, "open_defects": len(d),
            "overdue_maintenance": "Yes" if t.tail_id in overdue_tails else "No",
            "parts_stockout": stockout, "aog_events": aog_count.get(t.tail_id, 0),
            "risk_score": score, "risk_band": band(score),
        })
    return pd.DataFrame(rows)


def render(ctx):
    st.title("Fleet risk board")
    scores = score_fleet(ctx)
    counts = scores["risk_band"].value_counts()
    total_hours = float(ctx["aog"]["grounded_hours"].sum())
    open_crit = int(((ctx["defects"]["severity"] == "Critical")
                     & ctx["defects"]["status"].isin(["Open", "In progress"])).sum())

    st.metric("Tails scored", len(scores))
    st.metric("High-risk tails", int(counts.get("High", 0)))
    st.metric("Total grounded hours", round(total_hours, 1))
    st.metric("Open critical defects", open_crit)

    st.subheader("Tails by risk band")
    band_counts = (counts.reindex(["High", "Medium", "Low"]).fillna(0)
                   .astype(int).rename_axis("band").reset_index()
                   .rename(columns={"risk_band": "tails"}))
    st.bar_chart(band_counts.set_index("band"))

    st.subheader("Highest-risk tails")
    top = scores.sort_values("risk_score", ascending=False)
    st.dataframe(top[["tail_id", "fleet_type", "base_station", "risk_score",
                      "risk_band", "open_critical_defects", "open_defects",
                      "overdue_maintenance", "parts_stockout", "aog_events",
                      "readiness_pct"]])
    worst = top.iloc[0]
    st.write(f"Highest-risk tail: {worst['tail_id']} at {worst['risk_score']} "
             f"({worst['risk_band']}), {worst['open_critical_defects']} open "
             f"critical defects, base {worst['base_station']}.")
