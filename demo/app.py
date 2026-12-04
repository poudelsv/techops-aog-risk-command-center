"""TechOps AOG Risk Command Center — Streamlit demo.

Run guide (from the repo root):
    pip install -r demo/requirements.txt
    streamlit run demo/app.py

The app loads the sample CSVs in data/ (all synthetic sample data, not
real operational records — this repo is a PROTOTYPE) and discovers page
modules in demo/pages/ at runtime: each page exposes TITLE: str and
render(ctx), where ctx is a dict of pandas DataFrames. Add a new page by
dropping a module into demo/pages/; it appears in the sidebar with no
other change.
"""
import importlib.util
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PAGES_DIR = Path(__file__).resolve().parent / "pages"


@st.cache_data
def load_data():
    return {
        "stations": pd.read_csv(DATA / "stations.csv"),
        "fleet": pd.read_csv(DATA / "fleet_readiness.csv"),
        "maintenance": pd.read_csv(DATA / "maintenance_records.csv"),
        "defects": pd.read_csv(DATA / "defects.csv"),
        "parts": pd.read_csv(DATA / "parts_inventory.csv"),
        "aog": pd.read_csv(DATA / "aog_events.csv"),
    }


def discover_pages():
    pages = []
    for path in sorted(PAGES_DIR.glob("*.py")):
        if path.name.startswith("_"):
            continue
        spec = importlib.util.spec_from_file_location(
            f"demo_page_{path.stem}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        if hasattr(module, "TITLE") and hasattr(module, "render"):
            pages.append((module.TITLE, module))
    return pages


def main():
    st.set_page_config(page_title="TechOps AOG Risk Command Center",
                       layout="wide")
    st.sidebar.title("TechOps AOG Risk Command Center")
    st.sidebar.caption("PROTOTYPE — all data is synthetic sample data, "
                       "not real operational records.")
    ctx = load_data()
    pages = discover_pages()
    titles = [title for title, _ in pages]
    choice = st.sidebar.selectbox("Page", titles)
    for title, module in pages:
        if title == choice:
            module.render(ctx)
            break


if __name__ == "__main__":
    main()
