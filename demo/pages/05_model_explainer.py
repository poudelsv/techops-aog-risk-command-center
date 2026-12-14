"""Model explainer: what the risk score is, and what moves it.

The score is a transparent weighted sum, not a proprietary formula:
each factor is measured from the CSVs, multiplied by its weight, and
added up. The worked example at the bottom is computed live from the
data, so the numbers always match the current sample.
"""
import pandas as pd
import streamlit as st

TITLE = "Model explainer"

WEIGHTS = {"critical": 0.35, "overdue": 0.25, "stockout": 0.20,
           "readiness": 0.10, "history": 0.10}
FACTOR_DOCS = {
    "critical": "Open critical defects on the tail, capped at 3 and scaled "
                "by 3. Three or more open criticals maxes this factor out.",
    "overdue": "1 if the tail has any overdue maintenance record, else 0. "
               "It is binary: one overdue job counts the same as five.",
    "stockout": "1 if a required part for any open defect on the tail is "
                "out of stock (zero on hand) at the defect's station, else 0.",
    "readiness": "(100 - readiness_pct) / 100. A tail at 94% readiness "
                 "contributes 0.06; a tail at 60% contributes 0.40.",
    "history": "AOG events for the tail in the sample period, capped at 3 "
               "and scaled by 3. One past event is a third of this factor.",
}


def band(score):
    return "High" if score >= 60 else ("Medium" if score >= 35 else "Low")


def render(ctx):
    st.title("Model explainer")
    st.write("The risk score (0-100, higher is riskier) is a weighted sum "
             "of five factors. Every number below is computed from the "
             "sample CSVs, and the weights and bands are the only fixed "
             "constants. This is not a Palantir formula and does not claim "
             "to be one.")

    st.subheader("Weights")
    weights_df = pd.DataFrame([
        {"factor": k, "weight": WEIGHTS[k], "what it measures": FACTOR_DOCS[k]}
        for k in WEIGHTS
    ])
    st.dataframe(weights_df)
    st.write(f"Weights sum to {sum(WEIGHTS.values()):.2f}.")

    st.subheader("Bands")
    bands_df = pd.DataFrame([
        {"band": "High", "score": "60 and above",
         "meaning": "Act now: open criticals, overdue work or a stockout "
                    "are stacking up."},
        {"band": "Medium", "score": "35 to 59",
         "meaning": "Watch: one or two risk factors are present."},
        {"band": "Low", "score": "Below 35",
         "meaning": "No major factor firing right now."},
    ])
    st.dataframe(bands_df)

    st.subheader("What moves a score")
    st.write("Fixing the highest-weight factor moves the score fastest. "
             "Closing one open critical defect cuts the critical factor by "
             "a third (about 12 points at full weight). Clearing overdue "
             "maintenance removes the full 25 points of that factor. "
             "Restocking a part removes the 20-point stockout factor. "
             "Readiness and history move slowly: they are small weights "
             "and history only changes as new events happen.")

    st.subheader("Worked example: the highest-risk tail right now")
    fleet = ctx["fleet"]
    defects = ctx["defects"]
    maint = ctx["maintenance"]
    parts = ctx["parts"]
    aog = ctx["aog"]
    stock = {(r.part_id, r.station_id): r.on_hand for r in parts.itertuples()}
    open_def = defects[defects["status"].isin(["Open", "In progress"])]
    overdue_tails = set(maint.loc[maint["overdue"] == "Yes", "tail_id"])
    aog_count = aog.groupby("tail_id").size().to_dict()
    best = None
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
        if best is None or score > best[0]:
            best = (score, t.tail_id, factors, crit)
    score, tail_id, factors, crit = best
    st.metric("Highest-risk tail", tail_id)
    st.metric("Score", score)
    st.metric("Band", band(score))
    st.write(f"{tail_id} has {crit} open critical defects. Its points by "
             f"factor:")
    example_df = pd.DataFrame([
        {"factor": k, "weight": WEIGHTS[k],
         "factor value": round(factors[k], 2),
         "points": round(100 * WEIGHTS[k] * factors[k], 1)}
        for k in WEIGHTS
    ])
    st.dataframe(example_df)
    st.bar_chart(example_df.set_index("factor")["points"])
