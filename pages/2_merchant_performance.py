import streamlit as st
from pages.reports.format_id import number
from dashboard_ui import apply_design, page_heading, show_chart
import pandas as pd
import plotly.express as px
import os

st.set_page_config(page_title="Merchant Performance | QuickBite BI", page_icon="🏪", layout="wide")
apply_design("merchant")

page_heading("merchant",
    "Kinerja merchant",
    "Analisis performa merchant, volume pesanan, rating, dan kontribusi pendapatan berdasarkan data DWH.",
)

@st.cache_data
def load_data():
    path = os.path.join(os.path.dirname(__file__), '..', 'data', 'quickbite_marts', 'view_merchant_performance.csv')
    df = pd.read_csv(path)
    df['restaurant_id'] = df['restaurant_id'].astype('Int64')
    df['city'] = df['city'].fillna('Kota belum tercatat')
    df['merchant_rank'] = df['merchant_rank'].fillna(9999)
    return df

df = load_data()

# Interactive Filter in Expander
with st.expander("🔍 Filter Merchant & Kota", expanded=True):
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        cities = ['All'] + sorted(df['city'].unique().tolist())
        selected_city = st.selectbox("Pilih Kota", cities)
    with col_f2:
        top_n = st.slider("Jumlah merchant ditampilkan", 5, 50, 10)

if selected_city != 'All':
    df_filtered = df[df['city'] == selected_city]
else:
    df_filtered = df

known = df_filtered.dropna(subset=["restaurant_id"])
named = known.restaurant_name.notna().sum()
missing_id = df_filtered[df_filtered.restaurant_id.isna()]
st.caption(f"Nama restoran tersedia untuk {number(named)} dari {number(known.restaurant_id.nunique())} merchant. "
           "Merchant lainnya ditampilkan menggunakan ID transaksi.")

ranking, summary = st.columns([2, 1])
with ranking:
    st.subheader("Peringkat omzet")
    df_top = known.sort_values(by='merchant_sales', ascending=False).head(top_n)

    df_top = df_top.copy()
    df_top["merchant_label"] = df_top.apply(
        lambda row: f"{row.restaurant_name} · {row.restaurant_id}" if pd.notna(row.restaurant_name) else f"ID {row.restaurant_id}", axis=1)
    fig_bar = px.bar(
        df_top,
        x='merchant_sales',
        y='merchant_label',
        orientation='h',
        text_auto='.2s',
        color='merchant_sales',
        color_continuous_scale=['#8ebda9', '#17654f'],
        labels={'merchant_sales': 'Penjualan (INR)', 'merchant_label': 'Merchant'}
    )
    fig_bar.update_layout(yaxis={'categoryorder':'total ascending'}, height=max(360, len(df_top) * 24))
    show_chart(fig_bar)

with summary:
    leaders = known.groupby("restaurant_id").merchant_sales.sum().nlargest(5)
    total_sales = df_filtered.merchant_sales.sum()
    st.subheader("Konsentrasi omzet merchant")
    if total_sales > 0 and not leaders.empty:
        share = leaders.sum() / total_sales
        area = "seluruh kota" if selected_city == "All" else selected_city
        st.write(f"{len(leaders)} merchant teratas menyumbang {share:.1%} omzet di {area} "
                 f"(INR {leaders.sum():,.0f} dari INR {total_sales:,.0f}).")
        st.caption("Peringkat memakai ID merchant. Total omzet mencakup transaksi tanpa ID.")
    else:
        st.caption("Belum ada omzet atau ID merchant untuk menghitung kontribusi.")

st.subheader("Total untuk wilayah terpilih")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Merchant aktif", number(known.restaurant_id.nunique()))
col2.metric("Omzet merchant", f"INR {number(df_filtered['merchant_sales'].sum())}")
col3.metric("Jumlah pesanan", number(df_filtered['order_volume'].sum()))
rating = df_filtered.loc[df_filtered.average_rating > 0, "average_rating"].mean()
col4.metric("Rating rata-rata", f"{number(rating, 2)} / 5" if pd.notna(rating) else "—")

if not missing_id.empty:
    st.caption(f"Total mencakup {number(missing_id.order_volume.sum())} pesanan tanpa ID merchant "
               f"(INR {number(missing_id.merchant_sales.sum())}). Pesanan ini dikecualikan dari peringkat.")

st.subheader("Buku merchant")
st.dataframe(
    df_filtered[['restaurant_id', 'restaurant_name', 'city', 'order_volume', 'merchant_sales', 'average_rating', 'profile_status']]
    .sort_values(by='merchant_sales', ascending=False),
    width="stretch"
)
