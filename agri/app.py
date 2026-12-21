
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Agricultural Market Intelligence",
    page_icon="📊",
    layout="wide"
)

ROOT = Path(__file__).parent
DATA = ROOT / "data"

@st.cache_data
def load_data():
    df = pd.read_csv(DATA / "cleaned_tomato_data.csv")
    ranking = pd.read_csv(DATA / "market_performance_ranking.csv")
    monthly = pd.read_csv(DATA / "monthly_analysis.csv")
    coverage = pd.read_csv(DATA / "monthly_data_coverage.csv")

    df.columns = df.columns.str.strip()
    ranking.columns = ranking.columns.str.strip()
    monthly.columns = monthly.columns.str.strip()
    coverage.columns = coverage.columns.str.strip()

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])

    return df, ranking, monthly, coverage

df, ranking, monthly, coverage = load_data()

def find_col(frame, candidates):
    for col in candidates:
        if col in frame.columns:
            return col
    return None

price_col = find_col(df, ["modal_price", "Modal_Price", "average_price", "Average_Price"])
qty_col = find_col(df, ["quantity", "Quantity", "reported_quantity"])
market_col = find_col(df, ["market_id", "Market_ID", "market", "Market"])
date_col = "date"

if price_col is None or market_col is None:
    st.error("Required price or market column not found in the dataset.")
    st.write("Available columns:", list(df.columns))
    st.stop()

market_name_map = {
    1102: "Udumalpet",
    10146: "RS Puram",
    10147: "Singanallur",
    10148: "Pollachi Uzhavar Sandhai",
    10149: "Mettupalayam Uzhavar Sandhai",
    10150: "Kurichi Uzhavar Sandhai",
    10151: "Sulur Uzhavar Sandhai",
    10152: "Vadavalli Uzhavar Sandhai",
    10153: "Sundarapuram Uzhavar Sandhai",
    10321: "Palladam Uzhavar Sandhai",
    10323: "Tiruppur North Uzhavar Sandhai",
    10324: "Tiruppur South Uzhavar Sandhai",
    10325: "Dharapuram Uzhavar Sandhai",
    10326: "Kangayam Uzhavar Sandhai"
}

df["Market_Name"] = df[market_col].map(
    lambda x: market_name_map.get(int(float(x)), str(x))
    if pd.notna(x) else "Unknown"
)

st.title("Agricultural Market Intelligence")
st.caption("Tomato Market Analysis | Coimbatore District, Tamil Nadu")
st.markdown(
    "An interactive data analytics dashboard to explore tomato market "
    "prices, reported quantities, and market-level price variability."
)

# Sidebar filters
st.sidebar.header("Dashboard Filters")

min_date = df[date_col].min().date()
max_date = df[date_col].max().date()

date_range = st.sidebar.date_input(
    "Select date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

markets = sorted(df["Market_Name"].dropna().unique())
selected_markets = st.sidebar.multiselect(
    "Select markets",
    markets,
    default=markets
)

filtered = df[df["Market_Name"].isin(selected_markets)].copy()

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
    filtered = filtered[
        (filtered["date"].dt.date >= start_date) &
        (filtered["date"].dt.date <= end_date)
    ]

if filtered.empty:
    st.warning("No records available for the selected filters.")
    st.stop()

# KPIs
st.subheader("Market Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Records", f"{len(filtered):,}")
c2.metric("Markets Selected", f"{filtered['Market_Name'].nunique():,}")
c3.metric("Average Modal Price", f"₹{filtered[price_col].mean():,.2f}")
c4.metric(
    "Average Reported Quantity",
    f"{filtered[qty_col].mean():,.2f}" if qty_col else "Not available"
)

st.caption(
    f"Data period: {filtered['date'].min().date()} to "
    f"{filtered['date'].max().date()}"
)

st.divider()

# Price trend
st.subheader("1. Tomato Price Trend")

daily_price = (
    filtered.groupby("date", as_index=False)[price_col]
    .mean()
    .sort_values("date")
)

fig_price = px.line(
    daily_price,
    x="date",
    y=price_col,
    markers=True,
    title="Average Daily Modal Price"
)
fig_price.update_layout(
    xaxis_title="Date",
    yaxis_title="Modal Price (API-reported value)",
    template="plotly_white"
)
st.plotly_chart(fig_price, use_container_width=True)

# Quantity trend
if qty_col:
    st.subheader("2. Reported Market Quantity Trend")
    daily_qty = (
        filtered.groupby("date", as_index=False)[qty_col]
        .sum()
        .sort_values("date")
    )
    fig_qty = px.area(
        daily_qty,
        x="date",
        y=qty_col,
        title="Total Reported Quantity by Date"
    )
    fig_qty.update_layout(
        xaxis_title="Date",
        yaxis_title="Reported Quantity (API unit)",
        template="plotly_white"
    )
    st.plotly_chart(fig_qty, use_container_width=True)

# Market comparison
st.subheader("3. Market-wise Price Comparison")

market_summary = (
    filtered.groupby("Market_Name", as_index=False)
    .agg(
        Average_Price=(price_col, "mean"),
        Price_Records=(price_col, "count")
    )
    .sort_values("Average_Price", ascending=False)
)

fig_market = px.bar(
    market_summary,
    x="Market_Name",
    y="Average_Price",
    color="Average_Price",
    title="Average Modal Price by Market",
    hover_data=["Price_Records"]
)
fig_market.update_layout(
    xaxis_title="Market",
    yaxis_title="Average Modal Price",
    xaxis_tickangle=-40,
    template="plotly_white"
)
st.plotly_chart(fig_market, use_container_width=True)

# Ranking
st.subheader("4. Market Performance & Stability Ranking")

if "Market_Name" not in ranking.columns:
    rank_market_col = find_col(ranking, ["market_id", "Market_ID", "Market"])
    if rank_market_col:
        ranking["Market_Name"] = ranking[rank_market_col].map(
            lambda x: market_name_map.get(int(float(x)), str(x))
            if pd.notna(x) else "Unknown"
        )

st.dataframe(ranking, use_container_width=True, hide_index=True)

st.download_button(
    "Download Market Ranking CSV",
    ranking.to_csv(index=False).encode("utf-8"),
    file_name="market_performance_ranking.csv",
    mime="text/csv"
)

# Volatility chart
cv_col = find_col(ranking, ["Volatility_CV", "CV", "Price_CV"])
if cv_col and "Market_Name" in ranking.columns:
    st.subheader("5. Market Price Volatility")
    fig_cv = px.bar(
        ranking.sort_values(cv_col),
        x="Market_Name",
        y=cv_col,
        title="Price Volatility (Coefficient of Variation)",
        color=cv_col
    )
    fig_cv.update_layout(
        xaxis_tickangle=-40,
        xaxis_title="Market",
        yaxis_title="Coefficient of Variation (%)",
        template="plotly_white"
    )
    st.plotly_chart(fig_cv, use_container_width=True)

# Monthly analysis
st.subheader("6. Monthly Market Analysis")
st.dataframe(monthly, use_container_width=True, hide_index=True)

# Raw filtered data
st.subheader("7. Filtered Dataset")
st.dataframe(filtered, use_container_width=True, hide_index=True)

st.download_button(
    "Download Filtered Dataset CSV",
    filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_tomato_market_data.csv",
    mime="text/csv"
)

# Coverage
st.subheader("8. Data Coverage")
st.dataframe(coverage, use_container_width=True, hide_index=True)

st.info(
    "Interpretation note: The dashboard describes reported market prices "
    "and quantities in the source dataset. Quantity units and price units "
    "should be confirmed against the API documentation before using them "
    "for operational or financial decisions. The market ranking is an "
    "analytical comparison, not a guaranteed farmer-profit recommendation. "
    "Reporting coverage varies by month, so incomplete periods should be "
    "interpreted cautiously."
)

st.caption("Agricultural Market Intelligence | Data Analytics Portfolio Project")
