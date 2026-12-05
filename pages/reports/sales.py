from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from pages.reports.format_id import number

MART = Path(__file__).resolve().parents[2] / "data/quickbite_marts/view_executive_sales.csv"


def sales_report(page):
    if not MART.is_file():
        st.info("Data penjualan belum tersedia.")
        return pd.DataFrame()
    try:
        with st.spinner("Memuat laporan penjualan…"):
            sales = pd.read_csv(MART, parse_dates=["month_start"]).sort_values("month_start")
    except (OSError, ValueError, pd.errors.ParserError):
        st.error("Laporan penjualan gagal dibaca. Periksa berkas mart penjualan.")
        return pd.DataFrame()
    if sales.empty:
        st.info("Data penjualan belum tersedia.")
        return sales

    months = sales.month_start.dt.to_period("M").astype(str).tolist()
    all_months = "Seluruh periode"
    period_key = f"{page}_month"
    chart_key = f"{page}_revenue"
    stats, timeline = st.columns([1, 2.25])
    with stats:
        period = st.selectbox("Periode transaksi", [all_months, *reversed(months)], key=period_key)
        monthly = period != all_months
        selected = sales.loc[sales.month_start.dt.strftime("%Y-%m") == period] if monthly else sales
        revenue = selected.total_revenue.sum()
        orders = selected.order_volume.sum()
        average = revenue / orders if orders else None
        changes = [None, None, None]
        if monthly:
            previous = str(pd.Period(period, freq="M") - 1)
            if previous in months:
                prior = sales.iloc[months.index(previous)]
                bases = [prior.total_revenue, prior.order_volume,
                         prior.total_revenue / prior.order_volume if prior.order_volume else None]
                changes = [(value / base - 1) * 100 if base and value is not None else None
                           for value, base in zip([revenue, orders, average], bases)]
                st.caption(f"Pembanding · {previous}")
            else:
                st.caption("Belum ada periode pembanding.")
        else:
            st.caption(f"{months[0]} hingga {months[-1]} · {len(months)} bulan tercatat")

        values = [f"INR {number(revenue)}", number(orders), f"INR {number(average, 2)}" if average is not None else "—"]
        labels = ["Pendapatan", "Pesanan", "Rata-rata per pesanan"]
        for label, value, change in zip(labels, values, changes):
            delta = ("+" if change >= 0 else "") + number(change, 1) + "%" if change is not None else None
            st.metric(label, value, delta=delta)

        if all(change is not None for change in changes):
            phrases = []
            for label, change in zip(labels, changes):
                direction = "naik" if change > 0 else "turun"
                phrases.append(f"{label.lower()} {direction} {number(abs(change), 1)}%" if round(change, 1) else f"{label.lower()} stabil")
            st.write(f"Dibanding {previous}, {phrases[0]}, {phrases[1]}, dan {phrases[2]}.")
        elif not monthly:
            peak = sales.loc[sales.total_revenue.idxmax()]
            st.write(f"Pendapatan bulanan tertinggi tercatat pada {peak.month_start:%m/%Y}, sebesar INR {number(peak.total_revenue)}.")

    def select_bar():
        points = st.session_state[chart_key]["selection"]["points"]
        if points:
            st.session_state[period_key] = months[points[0]["point_index"]]

    with timeline:
        st.subheader("Pendapatan bulanan")
        st.caption("Pilih batang untuk melihat KPI dan rincian bulan tersebut.")
        fig = go.Figure(go.Bar(x=months, y=sales.total_revenue,
                               marker_color=["#b45323" if m == period else "#438373" for m in months],
                               unselected_marker_opacity=1,
                               hovertemplate="%{x}<br>INR %{y:,.0f}<extra></extra>"))
        fig.update_layout(template="plotly_white", paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
                          font_color="#193a32", height=420, clickmode="event+select", showlegend=False,
                          margin=dict(l=8, r=8, t=10, b=12), yaxis_title="INR")
        st.plotly_chart(fig, key=chart_key, on_select=select_bar, selection_mode="points",
                        theme=None, use_container_width=True, config={"scrollZoom": False})
    return selected
