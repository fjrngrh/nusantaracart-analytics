import io
import os
import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st
from generate_data import build_database

st.set_page_config(
    page_title="NusantaraCart | Executive & Logistics Analytics",
    page_icon="📊",
    layout="wide"
)

DB_PATH = "data/nusantaracart.duckdb"
if not os.path.exists(DB_PATH):
    build_database()

# --- KONEKSI & KUERI SQL ANALITIK ---

@st.cache_data(ttl=600)
def run_sql_query(query: str) -> pd.DataFrame:
    con = duckdb.connect(DB_PATH, read_only=True)
    result = con.execute(query).df()
    con.close()
    return result

def to_excel_bytes(df: pd.DataFrame) -> bytes:
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Filtered_Report")
    return output.getvalue()

# Muat daftar dimensi untuk filter sidebar
dim_df = run_sql_query("SELECT DISTINCT city, category, courier FROM fact_orders")

# --- SIDEBAR: KONTROL FILTER LINTAS DIVISI ---

st.sidebar.title("🎛️ Panel Kontrol Filter")
st.sidebar.caption("Filter berlaku serentak untuk seluruh tab metrik dan grafik.")

selected_cities = st.sidebar.multiselect(
    "Wilayah Kota:",
    options=sorted(dim_df["city"].unique()),
    default=sorted(dim_df["city"].unique())
)

selected_categories = st.sidebar.multiselect(
    "Kategori Produk:",
    options=sorted(dim_df["category"].unique()),
    default=sorted(dim_df["category"].unique())
)

selected_couriers = st.sidebar.multiselect(
    "Mitra Logistik (Kurir):",
    options=sorted(dim_df["courier"].unique()),
    default=sorted(dim_df["courier"].unique())
)

if not (selected_cities and selected_categories and selected_couriers):
    st.warning("Pilih minimal satu opsi pada setiap filter di sidebar untuk menampilkan data.")
    st.stop()

# Susun klausa WHERE SQL secara aman
cities_sql = ", ".join([f"'{c}'" for c in selected_cities])
cats_sql = ", ".join([f"'{c}'" for c in selected_categories])
couriers_sql = ", ".join([f"'{c}'" for c in selected_couriers])

main_sql = f"""
WITH enriched_orders AS (
    SELECT
        order_id,
        CAST(order_date AS DATE) AS order_date,
        STRFTIME(order_date, '%Y-%m') AS order_month,
        customer_id,
        city,
        category,
        courier,
        revenue,
        cogs,
        shipping_cost,
        (revenue - cogs - shipping_cost) AS net_profit,
        target_days,
        actual_days,
        CASE WHEN actual_days <= target_days THEN 1 ELSE 0 END AS is_on_time
    FROM fact_orders
    WHERE city IN ({cities_sql})
      AND category IN ({cats_sql})
      AND courier IN ({couriers_sql})
)
SELECT * FROM enriched_orders
"""

df = run_sql_query(main_sql)

# --- HEADER & KPI UTAMA ---

st.title("📊 NusantaraCart — Revenue & Logistics SLA Analytics")
st.markdown(
    "Dasbor kolaborasi **Finance, Commercial, dan Operations** berbasis **DuckDB SQL + Python** "
    "untuk memantau profitabilitas bersih dan ketepatan pengiriman (*On-Time SLA*)."
)

total_gmv = df["revenue"].sum()
total_profit = df["net_profit"].sum()
net_margin = (total_profit / total_gmv * 100) if total_gmv > 0 else 0
sla_rate = (df["is_on_time"].mean() * 100) if len(df) > 0 else 0
aov = df["revenue"].mean() if len(df) > 0 else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total GMV (Pendapatan)", f"Rp {total_gmv / 1_000_000:,.1f} Jt")
k2.metric("Net Profit & Margin", f"Rp {total_profit / 1_000_000:,.1f} Jt", f"{net_margin:.1f}% Margin")
k3.metric("SLA Ketepatan Kirim", f"{sla_rate:.1f}%", f"{len(df):,} Total Order")
k4.metric("Average Order Value (AOV)", f"Rp {aov:,.0f}")

st.divider()

# --- TABS ANALITIK MULTI-DIVISI ---

tab_exec, tab_ops, tab_sql = st.tabs([
    "📈 Ringkasan Eksekutif & Keuangan",
    "🚚 Performa Logistik & SLA Kurir",
    "🗄️ Audit Kueri SQL & Ekspor Excel"
])

with tab_exec:
    col1, col2 = st.columns([3, 2])
    with col1:
        st.subheader("Tren Bulanan: GMV vs Net Profit")
        monthly = df.groupby("order_month", as_index=False)[["revenue", "net_profit"]].sum()
        fig_trend = px.line(
            monthly,
            x="order_month",
            y=["revenue", "net_profit"],
            markers=True,
            labels={"order_month": "Bulan", "value": "Nominal (Rp)", "variable": "Metrik"}
        )
        fig_trend.update_layout(hovermode="x unified", margin=dict(l=0, r=0, t=20, b=0))
        st.plotly_chart(fig_trend, use_container_width=True)

    with col2:
        st.subheader("Kontribusi Profit per Kategori")
        cat_perf = df.groupby("category", as_index=False)[["revenue", "net_profit"]].sum()
        fig_cat = px.bar(
            cat_perf.sort_values("net_profit"),
            x="net_profit",
            y="category",
            orientation="h",
            text_auto=".2s",
            labels={"net_profit": "Net Profit (Rp)", "category": "Kategori"}
        )
        fig_cat.update_layout(margin=dict(l=0, r=0, t=20, b=0))
        st.plotly_chart(fig_cat, use_container_width=True)

with tab_ops:
    st.subheader("Analisis Ketepatan Pengiriman (SLA %) Berdasarkan Mitra Kurir & Kota")
    st.caption("Identifikasi hambatan rute pengiriman untuk evaluasi kontrak vendor logistik.")

    sla_courier = df.groupby("courier", as_index=False).agg(
        total_paket=("order_id", "count"),
        sla_on_time_pct=("is_on_time", lambda x: round(x.mean() * 100, 1)),
        rata_rata_hari=("actual_days", lambda x: round(x.mean(), 2))
    )

    c_ops1, c_ops2 = st.columns(2)
    with c_ops1:
        fig_sla = px.bar(
            sla_courier.sort_values("sla_on_time_pct", ascending=False),
            x="courier",
            y="sla_on_time_pct",
            color="courier",
            text="sla_on_time_pct",
            title="Persentase Pengiriman Tepat Waktu (%)",
            labels={"courier": "Kurir", "sla_on_time_pct": "On-Time SLA (%)"}
        )
        fig_sla.update_layout(showlegend=False, yaxis_range=[0, 105])
        st.plotly_chart(fig_sla, use_container_width=True)

    with c_ops2:
        heatmap_data = df.pivot_table(
            index="city",
            columns="courier",
            values="is_on_time",
            aggfunc=lambda x: round(x.mean() * 100, 1)
        )
        fig_heat = px.imshow(
            heatmap_data,
            text_auto=True,
            color_continuous_scale="RdYlGn",
            title="Heatmap SLA On-Time (%) per Kota & Kurir",
            labels=dict(x="Mitra Kurir", y="Kota Tujuan", color="SLA (%)")
        )
        st.plotly_chart(fig_heat, use_container_width=True)

with tab_sql:
    st.subheader("Transparansi Logika Metrik (Single Source of Truth)")
    st.markdown("Kueri SQL berikut dieksekusi langsung oleh mesin **DuckDB** di balik layar:")
    st.code(main_sql.strip(), language="sql")

    st.subheader("Pratinjau Data & Ekspor untuk Tim Bisnis")
    st.dataframe(df.head(100), use_container_width=True, hide_index=True)

    st.download_button(
        label="📥 Unduh Laporan Terfilter ke Excel (.xlsx)",
        data=to_excel_bytes(df),
        file_name="laporan_nusantaracart_terfilter.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
