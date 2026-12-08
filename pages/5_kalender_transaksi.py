import calendar
from pages.reports.format_id import month_name, number

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard_ui import apply_design, page_heading, show_chart
from pages.reports.activity import DAYS, daily_activity

st.set_page_config(page_title="Kalender Transaksi | QuickBite BI", page_icon="📅", layout="wide")
apply_design("calendar")

page_heading("calendar", "Kalender transaksi", "Bandingkan aktivitas antarhari dan pilih tanggal untuk membaca rinciannya.")
days = daily_activity()
if days.empty:
    st.info("Belum ada transaksi untuk ditampilkan.")
    st.stop()

periods = days.tanggal.dt.to_period("M")
left, right = st.columns(2)
period = left.selectbox("Bulan transaksi", sorted(periods.unique(), reverse=True), format_func=month_name)
metric = right.radio("Tampilkan", ["Pesanan", "Omzet"], horizontal=True)
month = days.loc[periods == period].set_index("tanggal")
weeks = calendar.Calendar().monthdayscalendar(period.year, period.month)
values, labels = [], []
for week in weeks:
    row, dates = [], []
    for day in week:
        if day:
            date = pd.Timestamp(period.year, period.month, day)
            value = month.at[date, ("pesanan" if metric == "Pesanan" else "omzet")] if date in month.index else 0
            row.append(value)
            dates.append(str(day))
        else:
            row.append(None)
            dates.append("")
    values.append(row)
    labels.append(dates)
week_labels = [f"Pekan {n + 1}" for n in range(len(weeks))]
fig = go.Figure(go.Heatmap(z=values, x=DAYS, y=week_labels, text=labels, texttemplate="%{text}",
                           colorscale=[[0, "#edf6ee"], [1, "#17654f"]], zmin=0,
                           xgap=3, ygap=3, hoverongaps=False,
                           colorbar=dict(title="INR" if metric == "Omzet" else "Pesanan"),
                           hovertemplate="Tanggal %{text} · %{x}<br>" + metric + " %{z:,.0f}<extra></extra>"))
fig.update_layout(height=310, margin=dict(l=8, r=8, t=8, b=8), yaxis_autorange="reversed")
grid, detail = st.columns([2, 1])
with grid:
    show_chart(fig)
    st.caption("Angka di dalam sel menunjukkan tanggal. Nilai nol berarti tidak ada transaksi tercatat.")
with detail:
    chosen = st.selectbox("Rincian tanggal", list(range(1, period.days_in_month + 1)),
                          index=int(month.index.max().day) - 1, key=f"date_{period}")
    date = pd.Timestamp(period.year, period.month, chosen)
    record = month.reindex([date], fill_value=0).iloc[0]
    orders, revenue = int(record.pesanan), record.omzet
    st.metric("Pesanan tercatat", number(orders))
    st.metric("Omzet", f"INR {number(revenue)}")
    st.metric("Rata-rata per pesanan", f"INR {number(revenue / orders)}" if orders else "—")
