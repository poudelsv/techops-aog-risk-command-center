"""Tail detail: one tail's risk score, broken down by factor.

Pick a tail and see exactly why it scored what it did. The factor math
is reimplemented here from the model spec in src/risk_model.py (same
weights and bands) so this page runs standalone from the repo root.
"""
import pandas as pd
import streamlit as st

TITLE = "Tail detail"

WEIGHTS = {"critical": 0.35, "overdue": 0.25, "stockout": 0.20,
           "readiness": 0.10, "history": 0.10}
FACTOR_LABELS = {
    "critical": "Open critical defects (capped at 3)",
    "overdue": "Overdue maintenance",
    "stockout": "Parts stockout for an open defect",
    "readiness": "Low fleet readiness",
    "history": "Recent AOG history (capped at 3 events)",
}


def band(score):
    return "High" if score >= 60 else ("Medium" if score >= 35 else "Low")


def tail_factors(ctx, tail_id):
    fleet = ctx["fleet"]
    defects = ctx["defects"]
    maint = ctx["maintenance"]
    parts = ctx["parts"]
    aog = ctx["aog"]
    row = fleet[fleet["tail_id"] == tail_id].iloc[0]
    stock = {(r.part_id, r.station_id): r.on_hand for r in parts.itertuples()}
    open_def = defects[(defects["tail_id"] == tail_id)
                       & defects["status"].isin(["Open", "In progress"])]
    crit = int((open_def["severity"] == "Critical").sum())
    stockout = 0
    for r in open_def.itertuples():
        if stock.get((r.required_part, r.station_id), 0) == 0:
            stockout = 1
            break
    overdue = bool(((maint["tail_id"] == tail_id)
                    & (maint["overdue"] == "Yes")).any())
    n_aog = int((aog["tail_id"] == tail_id).sum())
    factors = {
        "critical": min(crit, 3) / 3,
        "overdue": 1.0 if overdue else 0.0,
        "stockout": float(stockout),
        "readiness": (100 - float(row["readiness_pct"])) / 100,
        "history": min(n_aog, 3) / 3,
    }
    score = round(100 * sum(WEIGHTS[k] * factors[k] for k in WEIGHTS), 1)
    return row, open_def, factors, score, crit, overdue, stockout, n_aog


def render(ctx):
    st.title("Tail detail")
    fleet = ctx["fleet"]
    scores = {}
    for tail_id in fleet["tail_id"]:
        _, _, _, score, _, _, _, _ = tail_factors(ctx, tail_id)
        scores[tail_id] = score
    ranked = sorted(scores, key=lambda t: scores[t], reverse=True)
    tail_id = st.selectbox("Tail", ranked)
    row, open_def, factors, score, crit, overdue, stockout, n_aog = \
        tail_factors(ctx, tail_id)

    st.metric("Risk score", score)
    st.metric("Risk band", band(score))
    st.metric("Readiness", f"{float(row['readiness_pct']):.0f}%")
    st.write(f"{tail_id} — {row['fleet_type']}, base {row['base_station']}, "
             f"{crit} open critical defects, "
             f"{'overdue maintenance' if overdue else 'no overdue maintenance'}, "
             f"{'a required part is out of stock' if stockout else 'no stockout'}, "
             f"{n_aog} AOG events in the sample period.")

    st.subheader("What makes up the score")
    breakdown = pd.DataFrame([
        {"factor": FACTOR_LABELS[k], "weight": WEIGHTS[k],
         "factor value": round(factors[k], 2),
         "points": round(100 * WEIGHTS[k] * factors[k], 1)}
        for k in WEIGHTS
    ])
    st.dataframe(breakdown)
    st.bar_chart(breakdown.set_index("factor")["points"])
    st.write("Points are weight x factor value x 100. They sum to the "
             "risk score above.")

    st.subheader("Open defects on this tail")
    if len(open_def):
        st.dataframe(open_def[["defect_id", "report_date", "defect_type",
                               "severity", "required_part", "status",
                               "station_id"]].sort_values("severity"))
    else:
        st.write("No open defects on this tail.")

    st.subheader("AOG events for this tail")
    events = ctx["aog"][ctx["aog"]["tail_id"] == tail_id]
    if len(events):
        st.dataframe(events[["aog_id", "event_date", "station_id", "cause",
                             "grounded_hours", "status"]])
    else:
        st.write("No AOG events for this tail in the sample period.")
