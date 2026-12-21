
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Agri Market Intelligence", page_icon="📊", layout="wide")

DATA = Path(__file__).parent / "data"

@st.cache_data
def load_data():
    df = pd.read_csv(DATA / "cleaned_tomato_data.csv")
    rank = pd.read_csv(DATA / "market_performance_ranking.csv")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    return df, rank

df, ranking = load_data()

market_names = {
    1102:"Udumalpet",10146:"RS Puram",10147:"Singanallur",
    10148:"Pollachi Uzhavar Sandhai",10149:"Mettupalayam Uzhavar Sandhai",
    10150:"Kurichi Uzhavar Sandhai",10151:"Sulur Uzhavar Sandhai",
    10152:"Vadavalli Uzhavar Sandhai",10153:"Sundarapuram Uzhavar Sandhai",
    10321:"Palladam Uzhavar Sandhai",10323:"Tiruppur North Uzhavar Sandhai",
    10324:"Tiruppur South Uzhavar Sandhai",10325:"Dharapuram Uzhavar Sandhai",
    10326:"Kangayam Uzhavar Sandhai"
}

df["Market_Name"] = df["market_id"].apply(
    lambda x: market_names.get(int(float(x)), str(x)) if pd.notna(x) else "Unknown"
)

price_col = "modal_price"
qty_col = "quantity"

st.title("Agricultural Market Intelligence")
st.caption("Tomato Market Analytics | Coimbatore District, Tamil Nadu")
st.markdown("Explore market prices, reported quantities, market comparisons and historical trends.")

# Sidebar controls
st.sidebar.header("Interactive Controls")

date_range = st.sidebar.date_input(
    "Analysis period",
    value=(df.date.min().date(), df.date.max().date()),
    min_value=df.date.min().date(),
    max_value=df.date.max().date()
)

all_markets = sorted(df["Market_Name"].unique())
selected_markets = st.sidebar.multiselect(
    "Choose markets",
    all_markets,
    default=all_markets
)

chart_type = st.sidebar.selectbox(
    "Chart style",
    ["Line", "Bar", "Area"]
)

trend_period = st.sidebar.selectbox(
    "Trend interval",
    ["Daily", "Weekly", "Monthly"]
)

rolling_days = st.sidebar.slider(
    "Moving average window (records)",
    min_value=1, max_value=30, value=7
)

filtered = df[df["Market_Name"].isin(selected_markets)].copy()

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    filtered = filtered[
        filtered.date.dt.date.between(date_range[0], date_range[1])
    ]

if filtered.empty:
    st.warning("No data for the selected filters.")
    st.stop()

# Dynamic KPIs
st.subheader("Market Overview")
k1,k2,k3,k4 = st.columns(4)
k1.metric("Records", f"{len(filtered):,}")
k2.metric("Markets", filtered.Market_Name.nunique())
k3.metric("Average Modal Price", f"₹{filtered[price_col].mean():,.2f}")
k4.metric("Average Reported Quantity", f"{filtered[qty_col].mean():,.2f}")

st.divider()

# Price range filter
st.subheader("Price Range Filter")
low = float(filtered[price_col].min())
high = float(filtered[price_col].max())

if low < high:
    price_range = st.slider(
        "Select modal price range",
        min_value=low, max_value=high,
        value=(low, high)
    )
    filtered = filtered[
        filtered[price_col].between(price_range[0], price_range[1])
    ]

if filtered.empty:
    st.warning("No records in this price range.")
    st.stop()

# Resampling
freq = {"Daily":"D", "Weekly":"W", "Monthly":"ME"}[trend_period]
trend = (
    filtered.set_index("date")
    .groupby("Market_Name")[price_col]
    .resample(freq).mean()
    .reset_index()
    .rename(columns={price_col:"Average_Price"})
)

trend["Moving_Average"] = (
    trend.groupby("Market_Name")["Average_Price"]
    .transform(lambda x: x.rolling(rolling_days, min_periods=1).mean())
)

st.subheader("1. Interactive Price Trend")
fig = px.line(
    trend, x="date", y="Average_Price",
    color="Market_Name",
    title=f"{trend_period} Average Tomato Modal Price",
    markers=True
)

if st.checkbox("Show moving average"):
    ma = px.line(
        trend, x="date", y="Moving_Average",
        color="Market_Name", line_dash_sequence=["dash"]
    )
    for trace in ma.data:
        fig.add_trace(trace)

if chart_type == "Bar":
    fig = px.bar(trend, x="date", y="Average_Price", color="Market_Name")
elif chart_type == "Area":
    fig = px.area(trend, x="date", y="Average_Price", color="Market_Name")

fig.update_layout(template="plotly_white", hovermode="x unified")
st.plotly_chart(fig, use_container_width=True)

# Market comparison
st.subheader("2. Compare Markets")
compare_markets = st.multiselect(
    "Select 2 to 5 markets to compare",
    all_markets,
    default=all_markets[:min(3,len(all_markets))],
    key="compare"
)

if compare_markets:
    comp = filtered[filtered.Market_Name.isin(compare_markets)]
    comp_summary = comp.groupby("Market_Name", as_index=False).agg(
        Average_Price=(price_col,"mean"),
        Average_Quantity=(qty_col,"mean"),
        Records=(price_col,"count")
    )
    fig2 = px.bar(
        comp_summary, x="Market_Name", y="Average_Price",
        color="Market_Name", title="Selected Market Price Comparison",
        hover_data=["Average_Quantity","Records"]
    )
    fig2.update_layout(template="plotly_white")
    st.plotly_chart(fig2, use_container_width=True)
    st.dataframe(comp_summary, use_container_width=True, hide_index=True)

# Quantity chart
st.subheader("3. Reported Quantity Analysis")
quantity_summary = filtered.groupby("Market_Name", as_index=False)[qty_col].mean()
quantity_summary = quantity_summary.sort_values(qty_col, ascending=False)
fig3 = px.bar(
    quantity_summary, x="Market_Name", y=qty_col,
    color=qty_col, title="Average Reported Quantity by Market"
)
fig3.update_layout(template="plotly_white", xaxis_tickangle=-35)
st.plotly_chart(fig3, use_container_width=True)

# Ranking
st.subheader("4. Market Performance Ranking")
st.dataframe(ranking, use_container_width=True, hide_index=True)

# Detailed data
with st.expander("Explore detailed filtered records"):
    st.dataframe(
        filtered.sort_values("date", ascending=False),
        use_container_width=True,
        hide_index=True
    )

st.download_button(
    "Download filtered data",
    filtered.to_csv(index=False).encode("utf-8"),
    "tomato_filtered_market_data.csv",
    "text/csv"
)

st.download_button(
    "Download market comparison",
    ranking.to_csv(index=False).encode("utf-8"),
    "market_ranking.csv",
    "text/csv"
)

st.divider()
st.subheader("Data Interpretation & Limitations")
st.write(
    "This dashboard presents tomato market price and reported quantity "
    "patterns across 14 Coimbatore district markets. Rankings are analytical "
    "indicators, not guaranteed selling-price or profit recommendations. "
    "Price and quantity units should be validated against the original API "
    "documentation. Monthly reporting coverage varies, so incomplete periods "
    "should be interpreted cautiously."
)
st.caption("Agricultural Market Intelligence | Data Analytics Portfolio Project")
