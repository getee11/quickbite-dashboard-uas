import streamlit as st
from pages.reports.format_id import number
from dashboard_ui import apply_design, page_heading, photo_url, show_chart
import pandas as pd
import plotly.express as px
import os

st.set_page_config(page_title="Customer Demographics | QuickBite BI", page_icon="👥", layout="wide")
apply_design("customer")

page_heading("customer",
    "Demografi pelanggan",
    "Analisis perilaku belanja pelanggan berdasarkan kelompok usia, jenis kelamin, dan distribusi nilai transaksi.",
)

@st.cache_data
def load_data():
    path = os.path.join(os.path.dirname(__file__), '..', 'data', 'quickbite_marts', 'view_customer_demographics.csv')
    df = pd.read_csv(path)
    df['age_group'] = df['age_group'].fillna('Unknown')
    df['gender'] = df['gender'].fillna('Unknown')
    return df

df = load_data()

total_seg_sales = df.segment_sales.sum()
total_seg_vol = df.order_volume.sum()
profile, analysis = st.columns([1, 2])
with profile:
    img = photo_url("customer")
    if img:
        st.markdown(f'<img class="qb-profile-photo" src="{img}" alt="">', unsafe_allow_html=True)
    group = st.selectbox("Jelajahi kelompok usia", ["Semua usia", *sorted(df.age_group.unique())])
    if group != "Semua usia":
        df = df.loc[df.age_group == group]
    st.metric("Pelanggan dalam pilihan", number(df.customer_count.sum()))
    st.caption(f"{number(df.order_volume.sum())} pesanan · INR {number(df.segment_sales.sum())}")
with analysis:
    st.subheader("Kontribusi terhadap seluruh transaksi")
    if total_seg_sales > 0 and total_seg_vol > 0:
        ages = df.groupby("age_group", as_index=False)[["segment_sales", "order_volume"]].sum()
        ages["Omzet"] = ages.segment_sales / total_seg_sales
        ages["Pesanan"] = ages.order_volume / total_seg_vol
        fig_share = px.bar(ages, x="age_group", y=["Omzet", "Pesanan"], barmode="group",
                           labels={"age_group": "Kelompok usia", "value": "Kontribusi", "variable": ""},
                           color_discrete_sequence=["#17654f", "#b45323"])
        fig_share.update_yaxes(tickformat=".0%")
        fig_share.update_traces(hovertemplate="%{x} · %{y:.1%}<extra>%{fullData.name}</extra>")
        show_chart(fig_share)
        st.caption("Jika porsi omzet melebihi porsi pesanan, rata-rata nilai pesanan kelompok itu di atas rata-rata keseluruhan.")
    else:
        st.caption("Total omzet dan pesanan diperlukan untuk menghitung kontribusi.")

col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Omzet menurut usia dan gender")
    fig_bar = px.bar(
        df,
        x='age_group',
        y='segment_sales',
        color='gender',
        barmode='group',
        text_auto='.2s',
        color_discrete_map={'Unknown': '#536c91', 'Male': '#17654f', 'Female': '#b45323'},
        color_discrete_sequence=['#17654f', '#b45323', '#536c91'],
        labels={'segment_sales': 'Total Sales (INR)', 'age_group': 'Age Group', 'gender': 'Gender'}
    )
    fig_bar.update_layout(height=420)
    show_chart(fig_bar)

with col_b:
    st.subheader("Distribusi omzet menurut gender")
    fig_pie = px.pie(
        df,
        names='gender',
        color='gender',
        values='segment_sales',
        hole=0.4,
        color_discrete_map={'Unknown': '#536c91', 'Male': '#17654f', 'Female': '#b45323'},
        color_discrete_sequence=['#17654f', '#b45323', '#536c91']
    )
    fig_pie.update_layout(height=420)
    show_chart(fig_pie)

st.subheader("Rincian segmen")
st.dataframe(df, use_container_width=True)
