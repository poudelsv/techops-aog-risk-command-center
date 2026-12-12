"""Stations: grounded hours, open criticals and overdue work per station.

All numbers are computed from the CSVs passed in ctx. Grounded hours
come from AOG events, open criticals from defects at the station, and
overdue work from maintenance records at the station.
"""
import pandas as pd
import streamlit as st

TITLE = "Stations"


def render(ctx):
    st.title("Stations")
    stations = ctx["stations"]
    aog = ctx["aog"]
    defects = ctx["defects"]
    maint = ctx["maintenance"]

    hours = (aog.groupby("station_id")["grounded_hours"].sum()
             .rename("grounded_hours"))
    events = aog.groupby("station_id").size().rename("aog_events")
    open_crit = (defects[(defects["severity"] == "Critical")
                         & defects["status"].isin(["Open", "In progress"])]
                 .groupby("station_id").size().rename("open_critical_defects"))
    overdue = (maint[maint["overdue"] == "Yes"]
               .groupby("station_id").size().rename("overdue_records"))
    summary = (stations.set_index("station_id")
               .join([hours, events, open_crit, overdue])
               .fillna({"grounded_hours": 0, "aog_events": 0,
                        "open_critical_defects": 0, "overdue_records": 0})
               .reset_index())
    summary["grounded_hours"] = summary["grounded_hours"].round(1)
    for col in ["aog_events", "open_critical_defects", "overdue_records"]:
        summary[col] = summary[col].astype(int)
    summary = summary.sort_values("grounded_hours", ascending=False)

    st.metric("Stations", len(stations))
    st.metric("Total grounded hours", round(float(aog["grounded_hours"].sum()), 1))
    worst = summary.iloc[0]
    st.write(f"Most grounded hours: {worst['station_id']} "
             f"({worst['region']}, {worst['hub_type']}) at "
             f"{worst['grounded_hours']} hours across "
             f"{worst['aog_events']} AOG events.")

    st.subheader("Grounded hours by station")
    st.bar_chart(summary.set_index("station_id")["grounded_hours"])

    st.subheader("Station summary")
    st.dataframe(summary[["station_id", "region", "hub_type",
                          "maintenance_capability", "grounded_hours",
                          "aog_events", "open_critical_defects",
                          "overdue_records"]])

    st.subheader("Grounded hours by cause")
    by_cause = (aog.groupby("cause")["grounded_hours"].sum().round(1)
                .rename_axis("cause").reset_index()
                .sort_values("grounded_hours", ascending=False))
    st.bar_chart(by_cause.set_index("cause"))
    st.dataframe(by_cause)
