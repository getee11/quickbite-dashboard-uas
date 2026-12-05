from contextlib import closing
from pathlib import Path
import sqlite3

import pandas as pd
import streamlit as st

DATABASE = Path(__file__).resolve().parents[2] / "data/food_delivery_dw.db"
DAYS = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]


@st.cache_data(show_spinner="Memuat ringkasan transaksi…")
def read_days(modified):
    with closing(sqlite3.connect(f"{DATABASE.as_uri()}?mode=ro", uri=True)) as db:
        return pd.read_sql_query("""
            SELECT date(order_date) AS tanggal, COUNT(*) AS pesanan,
                   SUM(sales_amount) AS omzet
            FROM fact_orders_uas
            WHERE date(order_date) IS NOT NULL AND trim(currency, char(10) || char(13) || ' ') = 'INR'
            GROUP BY date(order_date) ORDER BY tanggal
        """, db, parse_dates=["tanggal"])


def daily_activity():
    if not DATABASE.is_file():
        st.error("Database transaksi belum tersedia. Periksa volume data QuickBite.")
        st.stop()
    try:
        return read_days(DATABASE.stat().st_mtime_ns)
    except (sqlite3.Error, pd.errors.DatabaseError, OSError):
        st.error("Ringkasan transaksi gagal dimuat. Periksa file warehouse dan tabel pesanan.")
        st.stop()
