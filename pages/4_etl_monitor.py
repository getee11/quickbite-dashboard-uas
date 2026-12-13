import streamlit as st
from dashboard_ui import apply_design, page_heading
import sqlite3
import pandas as pd
from contextlib import closing
from pathlib import Path

st.set_page_config(page_title="ETL Monitor | QuickBite BI", page_icon="🛠️", layout="wide")
apply_design("etl")

page_heading("etl",
    "Monitor gudang data",
    "Inspeksi real-time struktur Data Warehouse SQLite, jumlah baris tabel fakta & dimensi, serta alat kueri kustom.",
)

db_path = Path(__file__).resolve().parents[1] / 'data' / 'food_delivery_dw.db'

def open_database():
    return sqlite3.connect(db_path.as_uri() + "?mode=ro", uri=True)


@st.cache_data
def get_db_info(modified):
    with closing(open_database()) as conn:
        tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
        stats = []
        for (name,) in tables:
            identifier = name.replace('"', '""')
            count = conn.execute(f'SELECT COUNT(*) FROM "{identifier}"').fetchone()[0]
            stats.append({"Table Name": name, "Row Count": count})
    return db_path.stat().st_size / (1024*1024), stats


try:
    db_size_mb, stats = get_db_info(db_path.stat().st_mtime_ns)
except (OSError, sqlite3.Error):
    db_size_mb, stats = None, []

if db_size_mb is not None:
    col1, col2, col3 = st.columns(3)
    col1.metric("Database File Size", f"{db_size_mb:.2f} MB")
    col2.metric("Jumlah tabel", f"{len(stats)}")
    col3.metric("Storage Engine", f"SQLite {sqlite3.sqlite_version}")

else:
    st.error(f"Database tidak ditemukan di path: {db_path}")

schema, editor = st.tabs(["Katalog tabel", "Editor SQL"])
with schema:
    if stats:
        st.subheader("Jumlah baris per tabel")
        df_stats = pd.DataFrame(stats)
        st.dataframe(df_stats, width="stretch")
with editor:
    query = st.text_area("Masukkan SQL Query ke food_delivery_dw.db:", "SELECT * FROM fact_orders_uas LIMIT 5;")

    if st.button("Jalankan Query"):
        try:
            with closing(open_database()) as conn:
                allowed = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ,
                           sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE}
                conn.set_authorizer(lambda action, *_: sqlite3.SQLITE_OK if action in allowed else sqlite3.SQLITE_DENY)
                df_res = pd.read_sql_query(query, conn)
            st.success("Query berhasil dieksekusi!")
            st.dataframe(df_res, width="stretch")
        except Exception as e:
            st.error(f"Error SQL: {e}")
