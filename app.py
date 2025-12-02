import os
from dotenv import load_dotenv
load_dotenv()

import streamlit as st
import pandas as pd
import plotly.express as px

from utils.insights import generate_insight

st.set_page_config(page_title="Food Sales Dashboard", layout="wide", page_icon="🍚")
st.title("🍚 Food Sales Dashboard (Interactive + Insights)")

st.sidebar.header("1️⃣ Data Source")

uploaded_file = st.sidebar.file_uploader(
    "Upload sales file (.csv, .xls, .xlsx)",
    type=["csv", "xls", "xlsx"],
)

use_sample = st.sidebar.checkbox(
    "Use sample Excel from data/ folder",
    value=not bool(uploaded_file),
)

@st.cache_data
def load_file(path: str) -> pd.DataFrame:
    if path.lower().endswith(".csv"):
        return pd.read_csv(path)
    else:
        return pd.read_excel(path)

@st.cache_data
def load_from_upload(file) -> pd.DataFrame:
    name = file.name.lower()
    if name.endswith(".csv"):
        return pd.read_csv(file)
    else:
        return pd.read_excel(file)

df = None

try:
    if uploaded_file is not None:
        df = load_from_upload(uploaded_file)
        st.success("✅ File uploaded successfully")
    elif use_sample:
        sample_path_xlsx = os.path.join("data", "food_sales_sample.xlsx")
        sample_path_xls = os.path.join("data", "food_sales_sample.xls")
        if os.path.exists(sample_path_xlsx):
            df = load_file(sample_path_xlsx)
        elif os.path.exists(sample_path_xls):
            df = load_file(sample_path_xls)
        else:
            st.error("Sample file not found in data/ folder.")
            st.stop()
        st.success("✅ Sample file loaded successfully")
    else:
        st.info("Upload a file or tick the sample checkbox in the sidebar.")
        st.stop()
except Exception as e:
    st.error(f"❌ Error loading file: {e}")
    st.stop()

required_cols = ["Region", "Product", "Date", "Quantity", "Revenue"]
missing = [c for c in required_cols if c not in df.columns]
if missing:
    st.warning(
        f"The following expected columns are missing: {missing}. "
        "Dashboard will use whatever columns are available."
    )

if "Date" in df.columns:
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Month"] = df["Date"].dt.to_period("M").astype(str)

st.sidebar.header("2️⃣ Filters")

if "Region" in df.columns:
    all_regions = sorted(df["Region"].dropna().unique().tolist())
    selected_regions = st.sidebar.multiselect(
        "Select Region(s)", options=all_regions, default=all_regions
    )
else:
    selected_regions = None

if "Product" in df.columns:
    all_products = sorted(df["Product"].dropna().unique().tolist())
    selected_products = st.sidebar.multiselect(
        "Select Product(s)", options=all_products, default=all_products
    )
else:
    selected_products = None

if "Date" in df.columns and df["Date"].notna().any():
    min_date = df["Date"].min()
    max_date = df["Date"].max()
    start_date, end_date = st.sidebar.date_input(
        "Date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
else:
    start_date = end_date = None

numeric_cols = [c for c in ["Revenue", "Quantity"] if c in df.columns]
metric_col = st.sidebar.selectbox(
    "Metric for charts & KPIs",
    options=numeric_cols,
    index=0 if "Revenue" in numeric_cols else 0,
)

df_filtered = df.copy()

if selected_regions is not None:
    df_filtered = df_filtered[df_filtered["Region"].isin(selected_regions)]

if selected_products is not None:
    df_filtered = df_filtered[df_filtered["Product"].isin(selected_products)]

if start_date and end_date and "Date" in df_filtered.columns:
    df_filtered = df_filtered[
        (df_filtered["Date"] >= pd.to_datetime(start_date))
        & (df_filtered["Date"] <= pd.to_datetime(end_date))
    ]

st.markdown("---")
st.subheader("📊 Filtered Data")
st.write(
    f"Showing **{len(df_filtered)}** rows "
    f"for regions {selected_regions} and products {selected_products}."
)
st.dataframe(df_filtered.reset_index(drop=True), use_container_width=True, height=300)

st.markdown("### 📌 Key Metrics")
k1, k2, k3, k4 = st.columns(4)

with k1:
    st.metric("Total Rows", len(df_filtered))

if metric_col in df_filtered.columns:
    total_metric = df_filtered[metric_col].sum()
    avg_metric = df_filtered[metric_col].mean()
    with k2:
        st.metric(f"Total {metric_col}", f"{total_metric:,.0f}")
    with k3:
        st.metric(f"Avg {metric_col}", f"{avg_metric:,.2f}")

if "Product" in df_filtered.columns and metric_col in df_filtered.columns and len(df_filtered) > 0:
    top_prod = (
        df_filtered.groupby("Product")[metric_col]
        .sum()
        .sort_values(ascending=False)
        .index[0]
    )
    with k4:
        st.metric("Top Product", top_prod)

st.markdown("### 📈 Visual Analysis")
c1, c2 = st.columns(2)

with c1:
    if "Product" in df_filtered.columns and metric_col in df_filtered.columns:
        prod_group = (
            df_filtered.groupby("Product")[metric_col]
            .sum()
            .reset_index()
            .sort_values(metric_col, ascending=False)
        )
        fig_prod = px.bar(
            prod_group,
            x="Product",
            y=metric_col,
            title=f"{metric_col} by Product",
            text_auto=True,
        )
        fig_prod.update_layout(xaxis_title="", yaxis_title=metric_col)
        st.plotly_chart(fig_prod, use_container_width=True)
    else:
        st.info("Need Product and numeric metric to show product-wise chart.")

with c2:
    if "Date" in df_filtered.columns and metric_col in df_filtered.columns:
        date_group = (
            df_filtered.groupby("Date")[metric_col]
            .sum()
            .reset_index()
            .sort_values("Date")
        )
        fig_date = px.line(
            date_group,
            x="Date",
            y=metric_col,
            title=f"{metric_col} over Time",
        )
        fig_date.update_layout(xaxis_title="Date", yaxis_title=metric_col)
        st.plotly_chart(fig_date, use_container_width=True)
    else:
        st.info("Need Date and numeric metric to show time-series chart.")

st.markdown("### 🥧 Region Share")
if "Region" in df_filtered.columns and metric_col in df_filtered.columns:
    region_group = (
        df_filtered.groupby("Region")[metric_col]
        .sum()
        .reset_index()
        .sort_values(metric_col, ascending=False)
    )
    fig_region = px.pie(
        region_group,
        names="Region",
        values=metric_col,
        title=f"{metric_col} Share by Region",
        hole=0.4,
    )
    st.plotly_chart(fig_region, use_container_width=True)
else:
    st.info("Need Region and numeric metric to show share by region.")

st.markdown("### 🤖 Automated Analysis")
insight_text = generate_insight(df_filtered)
st.info(insight_text)

st.caption("Upload your own Excel/CSV file or use the sample in data/ to explore the dashboard.")
