import streamlit as st
from dashboard_ui import apply_design, page_heading, show_chart
from pages.reports.sales import sales_report
import plotly.express as px

st.set_page_config(page_title="Executive Sales | QuickBite BI", page_icon="📊", layout="wide")
apply_design("sales")

page_heading("sales",
    "Penjualan eksekutif",
    "Analisis tren pendapatan bulanan, pertumbuhan omzet, dan Average Order Value (AOV) QuickBite Delivery.",
)

df = sales_report("sales")
if df.empty:
    st.stop()

col_a, col_b = st.columns(2)
with col_a:
    st.subheader("Volume pesanan")
    fig_vol = px.line(
        df,
        x='month_start',
        y='order_volume',
        markers=True,
        labels={'month_start': 'Bulan', 'order_volume': 'Jumlah pesanan'}
    )
    fig_vol.update_layout(height=380)
    show_chart(fig_vol)

with col_b:
    st.subheader("Nilai rata-rata pesanan")
    fig_aov = px.line(
        df,
        x='month_start',
        y='aov',
        markers=True,
        color_discrete_sequence=['#17654f'],
        labels={'month_start': 'Bulan', 'aov': 'Rata-rata per pesanan (INR)'}
    )
    fig_aov.update_layout(height=380)
    show_chart(fig_aov)

st.subheader("Buku penjualan")
st.dataframe(df, use_container_width=True)
