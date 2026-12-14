# TechOps AOG Risk Command Center — 14-day milestone plan

> **Status: COMPLETE (Dec 13, 2026).** All seven milestone steps landed
> and the demo was verified end-to-end ahead of the Dec 17 demo day:
> `streamlit run demo/app.py` starts cleanly and all five pages render
> without errors (24 tails scored, 8 High, 999.4 grounded hours,
> highest-risk tail T-07 at 78.1, 49 of 96 parts rows below reorder).
> Sessions 6–7 were pulled forward and landed together on Dec 13.

Dec 4–17, 2026. Goal: turn the repo from a working pipeline plus
analysis into a **workable project with a live demo** — a Streamlit app
a recruiter can run and click through, where every number on screen is
computed from the sample CSVs.

## How the 14 days are structured

7 work sessions, about every other day, alternating with the vendor
project (the other project gets the in-between days, same as the daily
commit automation). Each session ships exactly one demo build step as
one meaningful commit — the step queue lives in
`scripts/milestone_steps.py` and the daily automation consumes one step
per AOG day. Dec 17 is demo day: final verification and an end-to-end
run-through, not new build work.

| Session | Date | Step | Deliverable |
|---|---|---|---|
| 1 | Fri Dec 4 | demo-scaffold | `demo/app.py` — Streamlit app with page discovery |
| 2 | Sun Dec 6 | demo-requirements | `demo/requirements.txt` — streamlit, pandas pins |
| 3 | Tue Dec 8 | demo-fleet-board | `demo/pages/01_fleet_board.py` — fleet risk board |
| 4 | Thu Dec 10 | demo-tail-detail | `demo/pages/02_tail_detail.py` — one tail's score breakdown |
| 5 | Sat Dec 12 | demo-stations | `demo/pages/03_stations.py` — stations: hours, criticals, overdue |
| 6 | Mon Dec 14 | demo-parts-alerts | `demo/pages/04_parts_alerts.py` — parts below reorder, stockout risk |
| 7 | Wed Dec 16 | demo-model-explainer | `demo/pages/05_model_explainer.py` — weights, bands, what moves a score |
| — | Thu Dec 17 | demo day | Full verification, end-to-end run-through |

Note: Dec 14 is the American Airlines campus visit day, so session 6
is kept light (one page, no new plumbing). If it slips to Dec 15, the
plan still lands — Dec 17 is buffer, not build time.

## Per-session acceptance criteria

- **Session 1 — scaffold.** `streamlit run demo/app.py` from the repo
  root starts without error. The sidebar lists pages discovered from
  `demo/pages/` at runtime, and the synthetic-data / PROTOTYPE note is
  visible. No page needs to exist yet for the scaffold to load.
- **Session 2 — requirements.** `pip install -r demo/requirements.txt`
  installs cleanly (streamlit>=1.30, pandas>=2.0). The app still runs
  after a fresh install.
- **Session 3 — fleet board.** The board shows tails by band, the
  highest-risk tails ranked, total grounded hours and open critical
  defects — all computed from the CSVs, no hardcoded counts.
- **Session 4 — tail detail.** Picking a tail shows its score, its band,
  and its five factor contributions, which sum to the score. Open
  defects and AOG events for that tail are listed from the data.
- **Session 5 — stations.** Each station shows grounded hours, AOG event
  count, open critical defects and overdue records, plus grounded hours
  by cause.
- **Session 6 — parts alerts.** Parts below reorder are listed with
  shortfall and lead time, and open defects whose required part is out
  of stock at their station are flagged.
- **Session 7 — model explainer.** Weights, bands and what moves a score
  are shown, with a worked example computed live from the highest-risk
  tail in the current sample.

## Demo acceptance criteria (must all hold by Dec 17)

1. `streamlit run demo/app.py` from the repo root starts and renders
   all five pages with no errors.
2. Every page computes its numbers from the real CSVs in `data/`
   (pandas). The only hardcoded numbers are documented constants: the
   risk weights (0.35 / 0.25 / 0.20 / 0.10 / 0.10) and the bands
   (High >= 60, Medium >= 35, Low < 35).
3. The run guide in this document (below) and the header comment in
   `demo/app.py` describe the same steps.
4. The synthetic-data / PROTOTYPE note is visible in the app.
5. The project is demoable end-to-end: a stranger can clone the repo,
   install, run, and explain what the command center does in five
   minutes.

## Demo run guide

Prerequisites: Python 3.10+.

```bash
git clone https://github.com/poudelsv/techops-aog-risk-command-center.git
cd techops-aog-risk-command-center
pip install -r demo/requirements.txt
streamlit run demo/app.py
```

Then open the URL Streamlit prints (usually http://localhost:8501).
Use the sidebar to switch pages: Fleet risk board, Tail detail,
Stations, Parts alerts, Model explainer.

What you will see: 24 tails scored from the sample data, 36 AOG events
totalling 999.4 grounded hours, and the factors behind every score.
Nothing on screen is a real operational record — all data is synthetic
sample data for this prototype.

Troubleshooting:
- `streamlit: command not found` — the install step did not run, or the
  wrong Python environment is active. Re-run the `pip install` line.
- Port 8501 already in use — run `streamlit run demo/app.py --server.port 8502`.
- A page shows an error — check the terminal output; the most common
  cause is running from the wrong directory (run from the repo root).

## After Dec 17: what is next

Done: this project is demoable end-to-end as of Dec 13, 2026. The next
project (airline-outage-snowflake) was chosen from the existing GitHub
repos and starts its own daily publishing run on Dec 14, 2026.
