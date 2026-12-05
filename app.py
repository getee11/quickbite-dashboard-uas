import streamlit as st
import plotly.graph_objects as go
import pandas as pd

from dashboard_ui import apply_design, photo_url
from pages.reports.format_id import month_name, number
from pages.reports.activity import DAYS, daily_activity
from pages.reports.sales import sales_report

st.set_page_config(page_title="QuickBite | Buku layanan", page_icon="🍋", layout="wide")
apply_design("home")

home_img = photo_url("brasserie")
if home_img:
    st.markdown(
        f'<header class="qb-strip"><div><h1>Buku layanan</h1><p>Omzet, pesanan, dan ritme penjualan QuickBite.</p></div>'
        f'<img src="{home_img}" alt=""></header>', unsafe_allow_html=True,
    )
else:
    st.markdown('<header class="qb-strip"><div><h1>Buku layanan</h1><p>Omzet, pesanan, dan ritme penjualan QuickBite.</p></div></header>', unsafe_allow_html=True)

mode = st.radio("Tampilan beranda", ["Ikhtisar bulanan", "Bandingkan periode", "Direktori laporan"],
                horizontal=True)
if mode == "Bandingkan periode":
    sales_report("home")
elif mode == "Direktori laporan":
    for col, (key, route, label) in zip(st.columns(3), [
        ("sales", "1_executive_sales", "Tren penjualan"),
        ("merchant", "2_merchant_performance", "Peringkat merchant"),
        ("customer", "3_customer_demographics", "Profil pelanggan"),
    ]):
        img = photo_url(key)
        if img:
            col.markdown(f'<img class="qb-index-photo" alt="" src="{img}">', unsafe_allow_html=True)
        col.page_link(f"pages/{route}.py", label=f"{label} →")
    st.page_link("pages/5_kalender_transaksi.py", label="Kalender transaksi →")
    st.page_link("pages/4_etl_monitor.py", label="Monitor gudang data →")
    st.page_link("pages/6_mti_sus_evaluation.py", label="Evaluasi MTI & SUS (20 Responden) →")
else:
    days = daily_activity()
    if days.empty:
        st.info("Belum ada transaksi tercatat.")
        st.stop()
    periods = days.tanggal.dt.to_period("M")
    summary, rhythm = st.columns([1, 1.6], gap="large")
    with summary:
        period = st.selectbox("Periode transaksi", sorted(periods.unique(), reverse=True), format_func=month_name)
        month = days.loc[periods == period]
        peak = month.loc[month.pesanan.idxmax()]
        orders = month.pesanan.sum()
        revenue = month.omzet.sum()

        st.markdown(f'<section class="qb-month-sheet"><h2>Omzet tercatat</h2>'
                f'<strong>INR {number(revenue)}</strong><dl><dt>Pesanan</dt><dd>{number(orders)}</dd>'
                f'<dt>Rata-rata per pesanan</dt><dd>INR {number(revenue / orders)}</dd></dl></section>', unsafe_allow_html=True)

        # Perbandingan periode
        sales = pd.read_csv(
            "data/quickbite_marts/view_executive_sales.csv",
            parse_dates=["month_start"]
        ).sort_values("month_start")
        months = sales.month_start.dt.to_period("M").astype(str).tolist()
        current_str = str(period)
        if current_str in months:
            idx = months.index(current_str)
            current_rev = sales.iloc[idx].total_revenue
            current_avg = sales.iloc[idx].total_revenue / sales.iloc[idx].order_volume if sales.iloc[idx].order_volume else None
            narasi = []
            if idx > 0:
                prev_rev = sales.iloc[idx - 1].total_revenue
                diff_pct = ((current_rev - prev_rev) / prev_rev * 100) if prev_rev else 0
                arah = "naik" if diff_pct > 0 else "turun"
                narasi.append(f"Omzet {period.month:02d}/{period.year} {arah} {abs(diff_pct):.1f}% dibanding bulan lalu.")
            if current_avg:
                overall_avg = sales.total_revenue.sum() / sales.order_volume.sum() if sales.order_volume.sum() else None
                if overall_avg:
                    avg_diff = ((current_avg - overall_avg) / overall_avg * 100)
                    arah_avg = "di atas" if avg_diff > 0 else "di bawah"
                    narasi.append(f"Rata-rata per pesanan {arah_avg} rata-rata keseluruhan ({abs(avg_diff):.1f}%).")
            if len(narasi) == 0:
                narasi.append("Data bulan ini ditetapkan sebagai basis awal analisis.")
            st.html(f'<aside class="qb-insight"><strong>Catatan penjualan</strong>'
                    f'<p>{" ".join(narasi)}</p></aside>')

        st.write(f"Puncak volume terjadi pada {peak.tanggal:%d/%m}: {number(peak.pesanan)} pesanan.")
        st.page_link("pages/5_kalender_transaksi.py", label="Telusuri kalender transaksi →")
    with rhythm:
        st.subheader("Omzet harian")
        dates = pd.date_range(period.start_time, min(period.end_time.normalize(), days.tanggal.max()))
        timeline = month.set_index("tanggal").reindex(dates, fill_value=0)
        fig = go.Figure(go.Scatter(x=dates, y=timeline.omzet, mode="lines+markers",
                                   line=dict(color="#17654f", width=2), marker_size=5,
                                   text=[f"INR {number(v)}" for v in timeline.omzet],
                                   hovertemplate="%{x|%d/%m} · %{text}<extra></extra>"))
        fig.update_layout(height=265, margin=dict(t=18, b=15, l=12, r=12), separators=",.",
                          yaxis_title="INR", xaxis_tickformat="%d/%m")
        from dashboard_ui import show_chart
        show_chart(fig)
        with st.expander("Rincian omzet harian"):
            st.table(pd.DataFrame({"Tanggal": dates.strftime("%d/%m/%Y"),
                                   "Omzet (INR)": timeline.omzet.map(number).to_list()}))
    with st.container():
        st.subheader("Ritme pesanan")
        st.caption(f"Jumlah pesanan menurut hari · {period.month:02d}/{period.year}")
        counts = month.groupby(month.tanggal.dt.weekday).pesanan.sum().reindex(range(7), fill_value=0)
        bars = "".join(
            f'<li><span>{day}</span><meter min="0" max="{counts.max()}" value="{count}"></meter><b>{count}</b></li>'
            for day, count in zip(DAYS, counts)
        )
        st.markdown(f'<ul class="qb-week">{bars}</ul>', unsafe_allow_html=True)
    st.caption(f"Arsip transaksi · {days.tanggal.min():%d/%m/%Y} — {days.tanggal.max():%d/%m/%Y}")
