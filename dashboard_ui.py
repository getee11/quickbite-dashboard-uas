from html import escape
from pathlib import Path
import base64
import re

import streamlit as st

ASSETS = Path(__file__).parent / "assets"


def photo_url(key: str) -> str:
    path = ASSETS / f"{key}.jpg"
    if not path.exists():
        return ""
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{data}"


def topography_document():
    folder = ASSETS.parent / "static" / "topography"
    html = (folder / "topography.html").read_text()

    def embed(match):
        path = folder / "assets" / match.group(1)
        mime = "text/css" if path.suffix == ".css" else "text/javascript"
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        return f'"data:{mime};base64,{data}"'

    return re.sub(r'"\./assets/([\w.-]+\.(?:js|css))"', embed, html)


def apply_design(current: str):
    styles = (ASSETS / "style.css").read_text()
    st.html(f"<style>{styles}</style>")
    with st.sidebar:
        st.html('<div class="qb-brand"><span aria-hidden="true">Q</span><div>QuickBite'
                '<small>Analitik Pengiriman</small></div></div>')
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
                st.page_link(page, label=label, icon=f":material/{icon}:", width="stretch")

    motion = ASSETS / "motion.html"
    topo_module = ASSETS / "topography.js"
    if motion.exists():
        motion_html = motion.read_text()
        if topo_module.exists():
            document = base64.b64encode(topography_document().encode()).decode("ascii")
            module = topo_module.read_text().replace("__QB_DOCUMENT__", document)
            source = base64.b64encode(module.encode()).decode("ascii")
            motion_html = motion_html.replace("__QB_TOPOGRAPHY_MODULE__", source)
        st.components.v1.html(motion_html, height=0, scrolling=False)


def page_heading(current, title, description):
    letters = "".join(
        f'<span class="qb-title-char" aria-hidden="true" style="--char-index:{index}">{escape(char)}</span>'
        if char != " " else '<span class="qb-title-space" aria-hidden="true"> </span>'
        for index, char in enumerate(title)
    )
    st.markdown(
        f'<header class="qb-desk qb-desk-{current}"><h1 aria-label="{escape(title)}">'
        f'<span class="qb-title-accessible">{escape(title)}</span>'
        f'<span class="qb-title-animated" aria-hidden="true">{letters}</span></h1>'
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
    st.plotly_chart(fig, width="stretch", theme=None, config={"scrollZoom": False})
