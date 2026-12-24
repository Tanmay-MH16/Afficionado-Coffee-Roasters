from pathlib import Path
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "Afficionado_Coffee_Roasters.xlsx"

@st.cache_data(show_spinner="Preparing coffee sales data...")
def load_data(uploaded_file=None):
    source = uploaded_file if uploaded_file is not None else DATA_PATH
    df = pd.read_excel(source, sheet_name="Transactions")
    required = [
        "transaction_id", "year", "transaction_time", "transaction_qty",
        "store_id", "store_location", "product_id", "unit_price",
        "product_category", "product_type", "product_detail"
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Dataset is missing required columns: {', '.join(missing)}")
    df = df[required].copy()
    df["transaction_time"] = pd.to_datetime(
        df["transaction_time"].astype(str), format="%H:%M:%S", errors="coerce"
    ).dt.time
    df["hour"] = pd.to_datetime(
        df["transaction_time"].astype(str), format="%H:%M:%S", errors="coerce"
    ).dt.hour
    df["revenue"] = df["transaction_qty"] * df["unit_price"]
    df["time_period"] = pd.cut(
        df["hour"], bins=[-1, 10, 14, 18, 23],
        labels=["Morning (00–10)", "Midday (11–14)", "Afternoon (15–18)", "Evening (19–23)"]
    )
    return df

def money(value):
    return f"${value:,.2f}"

def apply_filters(df, stores, categories, products, hours):
    out = df.copy()
    if stores:
        out = out[out["store_location"].isin(stores)]
    if categories:
        out = out[out["product_category"].isin(categories)]
    if products:
        out = out[out["product_type"].isin(products)]
    out = out[out["hour"].between(hours[0], hours[1])]
    return out

def build_insights(df):
    if df.empty:
        return ["No transactions match the current filters."]
    total_rev = df["revenue"].sum()
    by_hour = df.groupby("hour", observed=False).agg(revenue=("revenue","sum"), transactions=("transaction_id","count"))
    peak_hour = int(by_hour["revenue"].idxmax()) if not by_hour.empty else None
    slow_hour = int(by_hour["revenue"].idxmin()) if not by_hour.empty else None
    top_store = df.groupby("store_location")["revenue"].sum().idxmax()
    top_cat = df.groupby("product_category")["revenue"].sum().idxmax()
    insights = [
        f"**{top_store}** contributes the highest revenue among the currently selected locations.",
        f"**{top_cat}** is the leading product category by revenue in the filtered data.",
    ]
    if peak_hour is not None:
        insights.append(f"The highest-revenue transaction hour in this selection is **{peak_hour:02d}:00–{peak_hour:02d}:59**.")
    if slow_hour is not None:
        insights.append(f"The lowest-revenue transaction hour in this selection is **{slow_hour:02d}:00–{slow_hour:02d}:59**; interpret this alongside operating hours and transaction volume.")
    insights.append(f"Filtered revenue totals **{money(total_rev)}** across **{len(df):,} transactions**.")
    return insights
