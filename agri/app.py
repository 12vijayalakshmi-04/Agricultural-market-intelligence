
from pathlib import Path
import zipfile
import os

APP = Path("/content/Agriculture_Market_Intelligence_App")
DATA = APP / "data"
DATA.mkdir(parents=True, exist_ok=True)

code = r'''
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="Agri Market Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {
    background: #f1f5f9;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #dbe3ec;
}
section[data-testid="stSidebar"] {
    background: #f8fafc;
}
h1, h2, h3 {color: #17324d;}
</style>
""", unsafe_allow_html=True)

ROOT = Path(__file__).parent
DATA = ROOT / "data"

MARKETS = {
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

# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------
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

    df["market_id"] = pd.to_numeric(df["market_id"], errors="coerce")
    df = df.dropna(subset=["market_id"])
    df["market_id"] = df["market_id"].astype(int)
    df["Market_Name"] = df["market_id"].map(MARKETS).fillna(
        df["market_id"].astype(str)
    )

    return df, ranking, monthly, coverage

try:
    df, ranking, monthly, coverage = load_data()
except Exception as e:
    st.error(f"Unable to load project data: {e}")
    st.stop()

PRICE = "modal_price"
QUANTITY = "quantity"

if PRICE not in df.columns or QUANTITY not in df.columns:
    st.error("Required modal_price or quantity column is missing.")
    st.write(list(df.columns))
    st.stop()

# --------------------------------------------------
# HEADER
# --------------------------------------------------
st.title("AGRICULTURAL MARKET INTELLIGENCE")
st.markdown(
    "### Tomato Market Analytics & Farmer Decision Support"
)
st.caption(
    "COIMBATORE DISTRICT | TAMIL NADU | DATA ANALYTICS PROJECT"
)
st.divider()

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------
st.sidebar.title("CONTROL PANEL")
st.sidebar.caption("Customize your market analysis")

available_markets = sorted(df["Market_Name"].unique())

selected_markets = st.sidebar.multiselect(
    "Select Markets",
    available_markets,
    default=available_markets
)

min_date = df["date"].min().date()
max_date = df["date"].max().date()

date_selection = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(date_selection) != 2:
    st.info("Please select both start and end dates.")
    st.stop()

start_date, end_date = date_selection

if start_date > end_date:
    st.error("Start date must be before end date.")
    st.stop()

price_min = float(df[PRICE].min())
price_max = float(df[PRICE].max())

price_selection = st.sidebar.slider(
    "Modal Price Range",
    min_value=price_min,
    max_value=price_max,
    value=(price_min, price_max)
)

st.sidebar.divider()
st.sidebar.caption("Agricultural Market Intelligence | 2026")

filtered = df[
    (df["Market_Name"].isin(selected_markets)) &
    (df["date"].dt.date >= start_date) &
    (df["date"].dt.date <= end_date) &
    (df[PRICE].between(price_selection[0], price_selection[1]))
].copy()

if filtered.empty:
    st.warning("No records match your selected filters.")
    st.stop()

# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------
st.subheader("Market Overview")

average_price = filtered[PRICE].mean()
highest_price = filtered[PRICE].max()
lowest_price = filtered[PRICE].min()
average_quantity = filtered[QUANTITY].mean()

k1, k2, k3, k4 = st.columns(4)

k1.metric("Total Records", f"{len(filtered):,}")
k2.metric("Markets Selected", f"{filtered['Market_Name'].nunique()}")
k3.metric("Average Modal Price", f"₹{average_price:,.2f}")
k4.metric("Average Reported Quantity", f"{average_quantity:,.2f}")

st.caption(
    f"Selected period: {start_date} to {end_date} | "
    f"Selected markets: {filtered['Market_Name'].nunique()}"
)

# --------------------------------------------------
# TABS
# --------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Overview",
    "Price Explorer",
    "Market Comparison",
    "Risk Analysis",
    "Data Explorer"
])

# --------------------------------------------------
# TAB 1: OVERVIEW
# --------------------------------------------------
with tab1:
    st.subheader("Market Performance Overview")

    left, right = st.columns(2)

    with left:
        daily = (
            filtered.groupby("date", as_index=False)[PRICE]
            .mean()
            .sort_values("date")
        )

        fig = px.line(
            daily,
            x="date",
            y=PRICE,
            markers=True,
            title="Daily Average Modal Price"
        )
        fig.update_layout(
            template="plotly_white",
            hovermode="x unified",
            xaxis_title="Date",
            yaxis_title="Modal Price (API-reported value)"
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        market_avg = (
            filtered.groupby("Market_Name", as_index=False)[PRICE]
            .mean()
            .sort_values(PRICE, ascending=False)
        )

        fig = px.bar(
            market_avg,
            x="Market_Name",
            y=PRICE,
            color=PRICE,
            title="Average Price by Market",
            hover_data={PRICE:":.2f"}
        )
        fig.update_layout(
            template="plotly_white",
            xaxis_tickangle=-45,
            xaxis_title="Market",
            yaxis_title="Average Modal Price"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Monthly Price and Quantity")

    monthly_view = (
        filtered.assign(Month=filtered["date"].dt.to_period("M").astype(str))
        .groupby("Month", as_index=False)
        .agg(
            Average_Price=(PRICE, "mean"),
            Average_Quantity=(QUANTITY, "mean"),
            Records=(PRICE, "count")
        )
    )

    fig = px.line(
        monthly_view,
        x="Month",
        y="Average_Price",
        markers=True,
        title="Monthly Average Modal Price"
    )
    fig.update_layout(template="plotly_white")
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(monthly_view, use_container_width=True, hide_index=True)

# --------------------------------------------------
# TAB 2: PRICE EXPLORER
# --------------------------------------------------
with tab2:
    st.subheader("Interactive Price Explorer")

    c1, c2, c3 = st.columns(3)

    with c1:
        interval = st.selectbox(
            "Time Interval",
            ["Daily", "Weekly", "Monthly"]
        )

    with c2:
        chart_style = st.selectbox(
            "Chart Type",
            ["Line", "Bar", "Area"]
        )

    with c3:
        show_average = st.checkbox(
            "Show Moving Average",
            value=True
        )

    freq = {"Daily":"D", "Weekly":"W", "Monthly":"ME"}[interval]

    trend = (
        filtered.set_index("date")
        .groupby("Market_Name")[PRICE]
        .resample(freq)
        .mean()
        .reset_index()
        .rename(columns={PRICE:"Average_Price"})
    )

    trend["Moving_Average"] = (
        trend.groupby("Market_Name")["Average_Price"]
        .transform(lambda x: x.rolling(7, min_periods=1).mean())
    )

    if chart_style == "Bar":
        fig = px.bar(
            trend, x="date", y="Average_Price",
            color="Market_Name", barmode="group"
        )
    elif chart_style == "Area":
        fig = px.area(
            trend, x="date", y="Average_Price",
            color="Market_Name"
        )
    else:
        fig = px.line(
            trend, x="date", y="Average_Price",
            color="Market_Name", markers=True
        )

    if show_average and chart_style == "Line":
        for market in trend["Market_Name"].unique():
            sub = trend[trend["Market_Name"] == market]
            fig.add_trace(go.Scatter(
                x=sub["date"],
                y=sub["Moving_Average"],
                mode="lines",
                name=f"{market} - Moving Average",
                line=dict(dash="dash")
            ))

    fig.update_layout(
        template="plotly_white",
        hovermode="x unified",
        title=f"{interval} Price Explorer"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Price Distribution")

    fig = px.box(
        filtered,
        x="Market_Name",
        y=PRICE,
        color="Market_Name",
        points="outliers",
        title="Market-wise Price Distribution"
    )
    fig.update_layout(
        template="plotly_white",
        xaxis_tickangle=-40,
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# TAB 3: MARKET COMPARISON
# --------------------------------------------------
with tab3:
    st.subheader("Compare Markets")

    compare = st.multiselect(
        "Choose markets for comparison (2 to 5)",
        available_markets,
        default=available_markets[:min(3, len(available_markets))],
        max_selections=5
    )

    if len(compare) >= 2:
        compare_df = filtered[
            filtered["Market_Name"].isin(compare)
        ]

        comparison = (
            compare_df.groupby("Market_Name", as_index=False)
            .agg(
                Average_Price=(PRICE, "mean"),
                Minimum_Price=(PRICE, "min"),
                Maximum_Price=(PRICE, "max"),
                Average_Quantity=(QUANTITY, "mean"),
                Records=(PRICE, "count")
            )
        )

        fig = px.bar(
            comparison,
            x="Market_Name",
            y="Average_Price",
            color="Market_Name",
            title="Average Price Comparison",
            hover_data=["Minimum_Price","Maximum_Price","Records"]
        )
        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)

        fig = px.line(
            compare_df,
            x="date",
            y=PRICE,
            color="Market_Name",
            title="Historical Price Comparison"
        )
        fig.update_layout(
            template="plotly_white",
            hovermode="x unified"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            comparison,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Select at least two markets to compare.")

# --------------------------------------------------
# TAB 4: RISK ANALYSIS
# --------------------------------------------------
with tab4:
    st.subheader("Market Risk & Price Stability")

    risk = (
        filtered.groupby("Market_Name")[PRICE]
        .agg(["mean","std","min","max","count"])
        .reset_index()
    )

    risk["Volatility_CV"] = (
        risk["std"] / risk["mean"] * 100
    )
    risk["Volatility_CV"] = risk["Volatility_CV"].replace(
        [np.inf, -np.inf], np.nan
    )

    risk = risk.rename(columns={
        "mean":"Average_Price",
        "std":"Price_Std",
        "min":"Minimum_Price",
        "max":"Maximum_Price",
        "count":"Records"
    })

    risk["Stability_Rank"] = (
        risk["Volatility_CV"].rank(method="min").astype("Int64")
    )

    r1, r2 = st.columns(2)

    with r1:
        fig = px.bar(
            risk.sort_values("Volatility_CV"),
            x="Market_Name",
            y="Volatility_CV",
            color="Volatility_CV",
            title="Price Volatility by Market (CV %)"
        )
        fig.update_layout(
            template="plotly_white",
            xaxis_tickangle=-45
        )
        st.plotly_chart(fig, use_container_width=True)

    with r2:
        fig = px.scatter(
            risk,
            x="Volatility_CV",
            y="Average_Price",
            size="Records",
            color="Market_Name",
            hover_name="Market_Name",
            title="Average Price vs Price Volatility"
        )
        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Stability Analysis Table")
    st.dataframe(
        risk.sort_values("Volatility_CV"),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Lower CV indicates lower historical price variability in this dataset. "
        "It does not guarantee future price stability."
    )

    st.subheader("Original Market Performance Ranking")
    st.dataframe(
        ranking,
        use_container_width=True,
        hide_index=True
    )

# --------------------------------------------------
# TAB 5: DATA EXPLORER
# --------------------------------------------------
with tab5:
    st.subheader("Explore Market Records")

    search_market = st.selectbox(
        "Focus on a market",
        ["All Selected Markets"] + sorted(filtered["Market_Name"].unique())
    )

    data_view = filtered.copy()

    if search_market != "All Selected Markets":
        data_view = data_view[
            data_view["Market_Name"] == search_market
        ]

    sort_order = st.radio(
        "Sort records",
        ["Latest First", "Oldest First"],
        horizontal=True
    )

    data_view = data_view.sort_values(
        "date",
        ascending=(sort_order == "Oldest First")
    )

    st.write(f"Displaying {len(data_view):,} records")

    st.dataframe(
        data_view,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Filtered Dataset CSV",
        data_view.to_csv(index=False).encode("utf-8"),
        file_name="tomato_market_filtered_data.csv",
        mime="text/csv",
        use_container_width=True
    )

    st.download_button(
        "Download Market Ranking CSV",
        ranking.to_csv(index=False).encode("utf-8"),
        file_name="market_performance_ranking.csv",
        mime="text/csv",
        use_container_width=True
    )

    st.subheader("Data Coverage")
    st.dataframe(
        coverage,
        use_container_width=True,
        hide_index=True
    )

# --------------------------------------------------
# FOOTER
# --------------------------------------------------
st.divider()
st.subheader("Data Interpretation & Limitations")
st.write(
    "This dashboard presents tomato market price and reported quantity "
    "patterns based on the available Agmarknet dataset for 14 markets in "
    "Coimbatore district. Rankings are analytical indicators, not guaranteed "
    "selling-price or profit recommendations. Price and quantity units should "
    "be validated against the original API documentation before operational "
    "use. Monthly reporting coverage varies across the study period."
)

st.caption(
    "Agricultural Market Intelligence | Data Analytics Portfolio Project"
)
'''

(APP / "app.py").write_text(code, encoding="utf-8")

# ZIP updated project
output = Path("/content/Agriculture_Market_Intelligence_Advanced.zip")

with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk(APP):
        for file in files:
            path = Path(root) / file
            z.write(path, path.relative_to(APP))

print("SUCCESS: Advanced dashboard app.py created.")
print("Updated project ZIP:", output)

from google.colab import files
files.download(str(output))
'''

# Write the cell's intended Python source to a file for easy recovery
print("Paste the complete app code into your Colab cell and run it.")
