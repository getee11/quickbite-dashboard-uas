from html import escape
from pathlib import Path
import base64

import streamlit as st

ASSETS = Path(__file__).parent / "assets"


def photo_url(key: str) -> str:
    path = ASSETS / f"{key}.jpg"
    if not path.exists():
        return ""
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{data}"


def apply_design(current: str):
    st.html(f"<style>{(ASSETS / 'style.css').read_text()}</style>")
    with st.sidebar:
        st.html('<div class="qb-brand"><span aria-hidden="true">Q</span><div>QuickBite'
                '<small>Delivery Analytics</small></div></div>')
        routes = (
            ("home", "app.py", "Beranda", "home"),
            ("sales", "pages/1_executive_sales.py", "Penjualan", "monitoring"),
            ("merchant", "pages/2_merchant_performance.py", "Merchant", "storefront"),
            ("customer", "pages/3_customer_demographics.py", "Pelanggan", "group"),
            ("calendar", "pages/5_kalender_transaksi.py", "Kalender", "calendar_month"),
            ("etl", "pages/4_etl_monitor.py", "Monitor ETL", "storage"),
        )
        for key, page, label, icon in routes:
            with st.container(key=f"qb-nav-{'active' if key == current else key}"):
                st.page_link(page, label=label, icon=f":material/{icon}:", use_container_width=True)

    motion = ASSETS / "motion.html"
    if motion.exists():
        st.components.v1.html(motion.read_text(), height=0, scrolling=False)


def page_heading(current, title, description):
    st.markdown(
        f'<header class="qb-desk qb-desk-{current}"><h1>{escape(title)}</h1>'
        f'<p>{escape(description)}</p></header>',
        unsafe_allow_html=True,
    )


def show_chart(fig):
    fig.update_layout(template="plotly_white", paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
                      font=dict(color="#17654f", family="Helvetica, sans-serif"),
                      colorway=["#17654f", "#b45323", "#536c91"],
                      hoverlabel=dict(bgcolor="#193a32", font_color="#ffffff"))
    fig.update_xaxes(gridcolor="#dde7e1")
    fig.update_yaxes(gridcolor="#dde7e1")
    st.plotly_chart(fig, use_container_width=True, theme=None, config={"scrollZoom": False})
