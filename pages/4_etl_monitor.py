import streamlit as st
from dashboard_ui import apply_design, page_heading
import sqlite3
import pandas as pd
import os

st.set_page_config(page_title="ETL Monitor | QuickBite BI", page_icon="🛠️", layout="wide")
apply_design("etl")

page_heading("etl",
    "Monitor gudang data",
    "Inspeksi real-time struktur Data Warehouse SQLite, jumlah baris tabel fakta & dimensi, serta alat kueri kustom.",
)

db_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'food_delivery_dw.db')

@st.cache_data
def get_db_info():
    if not os.path.exists(db_path):
        return None, []
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row[0] for row in cursor.fetchall()]

    table_stats = []
    for t in tables:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {t}")
            cnt = cursor.fetchone()[0]
            table_stats.append({"Table Name": t, "Row Count": cnt})
        except:
            pass
    conn.close()
    return os.path.getsize(db_path) / (1024*1024), table_stats

db_size_mb, stats = get_db_info()

if db_size_mb is not None:
    col1, col2, col3 = st.columns(3)
    col1.metric("Database File Size", f"{db_size_mb:.2f} MB")
    col2.metric("Total Tables / Views", f"{len(stats)}")
    col3.metric("Storage Engine", f"SQLite {sqlite3.sqlite_version}")

else:
    st.error(f"Database tidak ditemukan di path: {db_path}")

schema, editor = st.tabs(["Katalog tabel", "Editor SQL"])
with schema:
    if stats:
        st.subheader("Jumlah baris per tabel")
        df_stats = pd.DataFrame(stats)
        st.dataframe(df_stats, use_container_width=True)
with editor:
    query = st.text_area("Masukkan SQL Query ke food_delivery_dw.db:", "SELECT * FROM fact_orders_uas LIMIT 5;")

    if st.button("Jalankan Query"):
        try:
            conn = sqlite3.connect(db_path)
            df_res = pd.read_sql_query(query, conn)
            conn.close()
            st.success("Query berhasil dieksekusi!")
            st.dataframe(df_res, use_container_width=True)
        except Exception as e:
            st.error(f"Error SQL: {e}")
