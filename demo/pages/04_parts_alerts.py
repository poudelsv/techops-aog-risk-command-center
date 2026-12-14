"""Parts alerts: stock below reorder, and open defects at stockout risk.

All numbers are computed from the CSVs passed in ctx. A part is "below
reorder" when on_hand is under reorder_level. An open defect is at
stockout risk when its required part has zero on hand at the defect's
station (a part with no inventory row at that station counts as zero,
matching the risk model).
"""
import pandas as pd
import streamlit as st

TITLE = "Parts alerts"


def render(ctx):
    st.title("Parts alerts")
    parts = ctx["parts"]
    defects = ctx["defects"]

    below = parts[parts["on_hand"] < parts["reorder_level"]].copy()
    below["shortfall"] = below["reorder_level"] - below["on_hand"]
    below["exposure_usd"] = (below["shortfall"] * below["unit_cost_usd"]).round(2)
    below = below.sort_values(["lead_time_days", "shortfall"],
                              ascending=False)

    open_def = defects[defects["status"].isin(["Open", "In progress"])].copy()
    merged = open_def.merge(
        parts, left_on=["required_part", "station_id"],
        right_on=["part_id", "station_id"], how="left")
    merged["on_hand"] = merged["on_hand"].fillna(0).astype(int)
    at_risk = merged[merged["on_hand"] == 0].sort_values("report_date")

    st.metric("Parts below reorder level",
              f"{len(below)} of {len(parts)}")
    st.metric("Open defects at stockout risk", len(at_risk))
    st.metric("Reorder exposure (shortfall x unit cost)",
              f"${float(below['exposure_usd'].sum()):,.2f}")
    st.write("Reorder exposure is the cost of bringing every below-reorder "
             "part back up to its reorder level at current unit cost.")

    st.subheader("Parts below reorder level")
    if len(below):
        st.dataframe(below[["part_id", "part_name", "station_id", "on_hand",
                            "reorder_level", "shortfall", "lead_time_days",
                            "unit_cost_usd", "exposure_usd"]])
    else:
        st.write("No parts below reorder level.")

    st.subheader("Open defects whose part is out of stock")
    if len(at_risk):
        st.dataframe(at_risk[["defect_id", "report_date", "tail_id",
                              "defect_type", "severity", "required_part",
                              "station_id", "on_hand"]])
    else:
        st.write("No open defects are waiting on an out-of-stock part.")
