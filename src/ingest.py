"""Load CSVs into PostgreSQL if DATABASE_URL is set, else SQLite (local fallback).
Schema is in sql/schema.sql. Usage: python -m src.ingest
(or DATABASE_URL=... python -m src.ingest)"""
import csv, os, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLES = {
    "stations": ("stations.csv", 5),
    "fleet_readiness": ("fleet_readiness.csv", 6),
    "maintenance_records": ("maintenance_records.csv", 8),
    "defects": ("defects.csv", 8),
    "parts_inventory": ("parts_inventory.csv", 7),
    "aog_events": ("aog_events.csv", 7),
}


def main():
    url = os.environ.get("DATABASE_URL")
    if url:
        import psycopg2
        conn = psycopg2.connect(url)
        cur = conn.cursor()
        cur.execute((ROOT / "sql/schema.sql").read_text())
        for table, (fn, _) in TABLES.items():
            with open(ROOT / "data" / fn) as f:
                cur.copy_expert(f"COPY {table} FROM STDIN WITH CSV HEADER", f)
        conn.commit()
        print("loaded to PostgreSQL")
        return
    db = ROOT / "analysis/aog_risk.sqlite"
    db.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(db)
    cur = conn.cursor()
    cur.executescript((ROOT / "sql/schema.sql").read_text()
                      .replace("SERIAL", "INTEGER")
                      .replace("NUMERIC(10,2)", "REAL")
                      .replace("DATE", "TEXT"))
    for table, (fn, n) in TABLES.items():
        cur.execute(f"DELETE FROM {table}")
        with open(ROOT / "data" / fn) as f:
            rows = list(csv.reader(f))
            cur.executemany(f"INSERT INTO {table} VALUES ({','.join('?' * n)})", rows[1:])
    conn.commit()
    print(f"loaded to SQLite fallback: {db}")


if __name__ == "__main__":
    main()
