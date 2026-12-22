
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ============================================================
# AGRICULTURAL MARKET INTELLIGENCE
# Tomato | Coimbatore District | Tamil Nadu
# ============================================================

st.set_page_config(
    page_title="Agricultural Market Intelligence",
    page_icon="🍅",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
ASSET_DIR = BASE_DIR / "assets"

DATA_FILE = DATA_DIR / "cleaned_tomato_data.csv"
TOMATO_IMAGE = ASSET_DIR / "tomato_farm.png"


# ============================================================
# MARKET NAME MAPPING
# ============================================================

MARKET_NAMES = {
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


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown("""
<style>

:root {
    --green: #174b35;
    --dark-green: #153d2c;
    --lime: #a8c95a;
    --cream: #f5f7ed;
}

/* MAIN BACKGROUND */

.stApp {
    background: #f5f7f2;
    color: #17251d;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #153d2c;
}

[data-testid="stSidebar"] > div {
    background: #153d2c;
}

/* SIDEBAR DEFAULT TEXT */

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #f4f7ed;
}

/* SIDEBAR BRAND */

.sidebar-brand {
    text-align: center;
    padding: 15px 5px 20px 5px;
}

.sidebar-brand h2 {
    color: #d7ed9b !important;
    font-size: 1.35rem;
    margin-bottom: 5px;
}

.sidebar-brand p {
    color: #dce8d5 !important;
    font-size: 0.78rem;
}

/* SIDEBAR INFORMATION CARDS */

.sidebar-info-card {
    background: #f3f7ee;
    border: 1px solid #dce8d5;
    border-radius: 12px;
    padding: 14px;
    margin: 12px 0;
}

.sidebar-info-card h4 {
    color: #174b35 !important;
    font-size: 1rem;
    margin: 0 0 12px 0;
}

.sidebar-info-card p {
    color: #52675a !important;
    font-size: 0.78rem;
    margin: 6px 0;
}

.sidebar-info-card strong {
    color: #174b35 !important;
}

.sidebar-info-card .info-value {
    color: #174b35 !important;
    font-size: 1.2rem;
    font-weight: 800;
    margin-bottom: 10px;
}

.sidebar-info-card .info-note {
    color: #68796d !important;
    font-size: 0.70rem;
    line-height: 1.5;
}

/* MAIN TITLE */

.main-title {
    color: #174b35;
    font-size: 2.1rem;
    font-weight: 800;
    margin-bottom: 5px;
}

.subtitle {
    color: #607467;
    font-size: 0.95rem;
    margin-bottom: 20px;
}

/* SECTION TITLES */

.section-title {
    color: #174b35;
    font-size: 1.35rem;
    font-weight: 750;
    margin-top: 12px;
    margin-bottom: 12px;
}

/* KPI CARDS */

.kpi {
    background: white;
    border: 1px solid #e0e9dd;
    border-left: 5px solid #7da64a;
    border-radius: 12px;
    padding: 16px;
    min-height: 110px;
    box-shadow: 0 2px 8px rgba(20, 60, 35, 0.05);
}

.kpi-label {
    color: #63766a;
    font-size: 0.82rem;
    margin-bottom: 8px;
}

.kpi-value {
    color: #174b35;
    font-size: 1.55rem;
    font-weight: 800;
}

.kpi-caption {
    color: #87968b;
    font-size: 0.72rem;
    margin-top: 5px;
}

/* HERO */

.hero {
    background: linear-gradient(110deg, #174b35, #39764c);
    color: white;
    padding: 24px;
    border-radius: 15px;
    margin-bottom: 20px;
}

.hero h2 {
    color: white;
    font-size: 1.65rem;
}

.hero p {
    color: #edf5e8;
    font-size: 0.92rem;
}

/* TABS */

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}

.stTabs [data-baseweb="tab"] {
    background: #e9f0e4;
    color: #174b35;
    border-radius: 8px;
    padding: 10px 16px;
}

.stTabs [aria-selected="true"] {
    background: #174b35 !important;
    color: white !important;
}

/* NOTES */

.small-note {
    background: #edf3e8;
    border-left: 4px solid #8bad5b;
    padding: 12px;
    border-radius: 7px;
    color: #52675a;
    font-size: 0.8rem;
}

/* DATAFRAME */

[data-testid="stDataFrame"] {
    border: 1px solid #e0e9dd;
    border-radius: 10px;
}

/* BUTTONS */

.stDownloadButton button {
    background: #174b35;
    color: white;
    border-radius: 8px;
    border: none;
}

.stDownloadButton button:hover {
    background: #286344;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# DATA LOADING
# ============================================================

@st.cache_data
def load_dataset(file_path):

    data = pd.read_csv(file_path)

    data.columns = (
        data.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    # DATE COLUMN

    if "date" not in data.columns:
        possible_dates = [
            col for col in data.columns
            if "date" in col
        ]

        if possible_dates:
            data = data.rename(
                columns={possible_dates[0]: "date"}
            )

    if "date" not in data.columns:
        raise ValueError("Dataset must contain a date column.")

    data["date"] = pd.to_datetime(
        data["date"],
        errors="coerce"
    )

    # MARKET ID

    if "market_id" not in data.columns:
        data["market_id"] = np.nan

    # MARKET NAME

    if "market_name" not in data.columns:
        data["market_name"] = data["market_id"].map(
            MARKET_NAMES
        )

    data["market_name"] = data["market_name"].fillna(
        data["market_id"].map(MARKET_NAMES)
    )

    data["market_name"] = data["market_name"].fillna(
        "Market " + data["market_id"].astype(str)
    )

    # NUMERIC COLUMNS

    numeric_columns = [
        "min_price",
        "max_price",
        "modal_price",
        "quantity"
    ]

    for col in numeric_columns:
        if col in data.columns:
            data[col] = pd.to_numeric(
                data[col],
                errors="coerce"
            )

    data = data.dropna(subset=["date"])

    data = data.sort_values("date")

    return data.reset_index(drop=True)


# ============================================================
# LOAD DATA
# ============================================================

if not DATA_FILE.exists():

    st.error(
        f"Dataset not found: {DATA_FILE}"
    )

    st.info(
        "Please check whether cleaned_tomato_data.csv "
        "is available inside agri/data/."
    )

    st.stop()


try:
    df = load_dataset(DATA_FILE)

except Exception as error:
    st.error(f"Unable to load dataset: {error}")
    st.stop()


if df.empty:
    st.error("The dataset contains no valid records.")
    st.stop()


# ============================================================
# COLUMN VALIDATION
# ============================================================

required_columns = [
    "min_price",
    "max_price",
    "modal_price",
    "quantity"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    st.error(
        "Missing required columns: "
        + ", ".join(missing_columns)
    )
    st.stop()


# ============================================================
# SIDEBAR BRANDING
# ============================================================

st.sidebar.markdown("""
<div class="sidebar-brand">
    <h2>🍅 AGRI INTELLIGENCE</h2>
    <p>Tomato Market Analytics</p>
    <p>Coimbatore | Tamil Nadu</p>
</div>
""", unsafe_allow_html=True)


st.sidebar.markdown("---")


# ============================================================
# SIDEBAR FILTERS
# ============================================================

st.sidebar.markdown("## Dashboard Filters")


date_min = df["date"].min().date()
date_max = df["date"].max().date()


date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(date_min, date_max),
    min_value=date_min,
    max_value=date_max
)


if isinstance(date_range, (tuple, list)):

    if len(date_range) == 2:
        date_start, date_end = date_range
    elif len(date_range) == 1:
        date_start = date_end = date_range[0]
    else:
        date_start, date_end = date_min, date_max

else:
    date_start = date_end = date_range


if date_start > date_end:
    date_start, date_end = date_end, date_start


available_markets = sorted(
    df["market_name"].dropna().unique().tolist()
)


selected_markets = st.sidebar.multiselect(
    "Select Markets",
    options=available_markets,
    default=available_markets
)


if not selected_markets:
    st.sidebar.warning(
        "Select at least one market to display the dashboard."
    )
    st.stop()


available_metrics = [
    col for col in [
        "modal_price",
        "min_price",
        "max_price"
    ]
    if col in df.columns
]


metric_labels = {
    "modal_price": "Modal Price",
    "min_price": "Minimum Price",
    "max_price": "Maximum Price"
}


price_col = st.sidebar.selectbox(
    "Select Price Metric",
    options=available_metrics,
    format_func=lambda x: metric_labels.get(x, x)
)


# ============================================================
# FILTER DATA
# ============================================================

filtered = df[
    (df["date"].dt.date >= date_start)
    &
    (df["date"].dt.date <= date_end)
    &
    (df["market_name"].isin(selected_markets))
].copy()


if filtered.empty:
    st.warning(
        "No records available for the selected filters. "
        "Please change the date range or markets."
    )
    st.stop()


# ============================================================
# SIDEBAR DATASET INFORMATION
# ============================================================

st.sidebar.markdown("---")


st.sidebar.markdown(f"""
<div class="sidebar-info-card">

    <h4>📊 Dataset Information</h4>

    <p>Original Records</p>
    <div class="info-value">{len(df):,}</div>

    <p>Filtered Records</p>
    <div class="info-value">{len(filtered):,}</div>

    <p>Selected Markets</p>
    <div class="info-value">
        {filtered["market_name"].nunique()}
    </div>

    <p class="info-note">
        Dataset coverage:
        {date_min:%d %b %Y} – {date_max:%d %b %Y}
    </p>

    <p class="info-note">
        Selected period:
        {date_start:%d %b %Y} – {date_end:%d %b %Y}
    </p>

</div>
""", unsafe_allow_html=True)


# ============================================================
# ABOUT THIS PROJECT
# ============================================================

st.sidebar.markdown("""
<div class="sidebar-info-card">

    <h4>🍅 About This Project</h4>

    <p>
        Agricultural Market Intelligence analyses historical
        tomato prices and reported quantities across
        Coimbatore markets.
    </p>

    <p><strong>Commodity:</strong> Tomato</p>

    <p><strong>Location:</strong> Coimbatore, Tamil Nadu</p>

    <p><strong>Analysis:</strong> Price, quantity and market stability</p>

    <p><strong>Data Source:</strong> CEDA Agri Market Data</p>

</div>
""", unsafe_allow_html=True)


# ============================================================
# SIDEBAR IMAGE
# ============================================================

if TOMATO_IMAGE.exists():
    st.sidebar.image(
        str(TOMATO_IMAGE),
        use_container_width=True
    )


# ============================================================
# MAIN HEADER
# ============================================================

st.markdown("""
<div class="main-title">
    Agricultural Market Intelligence
</div>

<div class="subtitle">
    Data-driven insights into tomato prices, market performance
    and price stability across Coimbatore markets.
</div>
""", unsafe_allow_html=True)


st.markdown("""
<div class="hero">

    <h2>Tomato Market Intelligence Dashboard</h2>

    <p>
        Explore historical price movements, compare market
        performance, analyse market stability and understand
        reported quantity patterns.
    </p>

</div>
""", unsafe_allow_html=True)


# ============================================================
# COMMON FUNCTIONS
# ============================================================

def format_number(value):

    if pd.isna(value):
        return "N/A"

    return f"{value:,.2f}"


def show_kpi(label, value, caption=""):

    st.markdown(f"""
    <div class="kpi">

        <div class="kpi-label">{label}</div>

        <div class="kpi-value">{value}</div>

        <div class="kpi-caption">{caption}</div>

    </div>
    """, unsafe_allow_html=True)


def chart_layout(fig, title=None):

    fig.update_layout(
        title=title,
        template="plotly_white",
        font=dict(
            family="Arial",
            color="#263c2e"
        ),
        title_font=dict(
            size=17,
            color="#174b35"
        ),
        margin=dict(
            l=20,
            r=20,
            t=55,
            b=20
        ),
        hoverlabel=dict(
            bgcolor="white",
            font_size=12
        )
    )

    return fig


# ============================================================
# KPI CALCULATIONS
# ============================================================

average_price = filtered[price_col].mean()
highest_price = filtered[price_col].max()
lowest_price = filtered[price_col].min()
average_quantity = filtered["quantity"].mean()

market_count = filtered["market_name"].nunique()
record_count = len(filtered)


# ============================================================
# DASHBOARD TABS
# ============================================================

overview, trends, compare, risk, explorer = st.tabs([
    "Overview",
    "Price Trends",
    "Market Comparison",
    "Risk & Stability",
    "Data Explorer"
])


# ============================================================
# TAB 1: OVERVIEW
# ============================================================

with overview:

    st.markdown(
        '<div class="section-title">Market Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        show_kpi(
            "Average Price",
            format_number(average_price),
            "Selected price metric"
        )

    with col2:
        show_kpi(
            "Highest Price",
            format_number(highest_price),
            "Maximum observed value"
        )

    with col3:
        show_kpi(
            "Lowest Price",
            format_number(lowest_price),
            "Minimum observed value"
        )

    with col4:
        show_kpi(
            "Average Quantity",
            format_number(average_quantity),
            "Reported quantity"
        )

    st.markdown("---")

    left, right = st.columns(2)

    # DAILY PRICE TREND

    with left:

        daily_price = (
            filtered.groupby("date")[price_col]
            .mean()
            .reset_index()
        )

        fig = px.line(
            daily_price,
            x="date",
            y=price_col,
            markers=True,
            title="Daily Average Price Trend",
            labels={
                "date": "Date",
                price_col: metric_labels[price_col]
            }
        )

        fig.update_traces(
            line=dict(width=2.5)
        )

        st.plotly_chart(
            chart_layout(fig),
            use_container_width=True
        )

    # MARKET PRICE COMPARISON

    with right:

        market_avg = (
            filtered.groupby("market_name")[price_col]
            .mean()
            .reset_index()
            .sort_values(price_col, ascending=False)
        )

        fig = px.bar(
            market_avg,
            x=price_col,
            y="market_name",
            orientation="h",
            title="Average Price by Market",
            labels={
                "market_name": "Market",
                price_col: metric_labels[price_col]
            }
        )

        fig.update_layout(
            yaxis=dict(autorange="reversed")
        )

        st.plotly_chart(
            chart_layout(fig),
            use_container_width=True
        )

    # QUANTITY TREND

    st.markdown(
        '<div class="section-title">Reported Quantity Trend</div>',
        unsafe_allow_html=True
    )

    quantity_trend = (
        filtered.groupby("date")["quantity"]
        .sum()
        .reset_index()
    )

    fig = px.area(
        quantity_trend,
        x="date",
        y="quantity",
        title="Daily Reported Quantity",
        labels={
            "date": "Date",
            "quantity": "Reported Quantity"
        }
    )

    st.plotly_chart(
        chart_layout(fig),
        use_container_width=True
    )

    # MONTHLY ANALYSIS

    monthly = filtered.copy()

    monthly["month"] = (
        monthly["date"].dt.to_period("M").astype(str)
    )

    monthly_summary = (
        monthly.groupby("month")
        .agg(
            average_price=(price_col, "mean"),
            total_quantity=("quantity", "sum"),
            records=(price_col, "count")
        )
        .reset_index()
    )

    st.markdown(
        '<div class="section-title">Monthly Market Summary</div>',
        unsafe_allow_html=True
    )

    st.dataframe(
        monthly_summary,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# TAB 2: PRICE TRENDS
# ============================================================

with trends:

    st.markdown(
        '<div class="section-title">Price Trend Analysis</div>',
        unsafe_allow_html=True
    )

    trend_type = st.radio(
        "Select Trend View",
        [
            "Daily",
            "Weekly",
            "Monthly"
        ],
        horizontal=True,
        key="trend_type"
    )

    trend_data = filtered.copy()

    if trend_type == "Daily":

        trend_data["period"] = (
            trend_data["date"].dt.date.astype(str)
        )

    elif trend_type == "Weekly":

        trend_data["period"] = (
            trend_data["date"]
            .dt.to_period("W")
            .astype(str)
        )

    else:

        trend_data["period"] = (
            trend_data["date"]
            .dt.to_period("M")
            .astype(str)
        )

    trend_summary = (
        trend_data.groupby(
            ["period", "market_name"]
        )[price_col]
        .mean()
        .reset_index()
    )

    fig = px.line(
        trend_summary,
        x="period",
        y=price_col,
        color="market_name",
        markers=True,
        title=f"{trend_type} Price Trend by Market",
        labels={
            "period": trend_type,
            price_col: metric_labels[price_col],
            "market_name": "Market"
        }
    )

    fig.update_layout(
        hovermode="x unified",
        legend_title="Market"
    )

    st.plotly_chart(
        chart_layout(fig),
        use_container_width=True
    )

    st.markdown("---")

    left, right = st.columns(2)

    # PRICE DISTRIBUTION

    with left:

        fig = px.histogram(
            filtered,
            x=price_col,
            nbins=30,
            title="Price Distribution",
            labels={
                price_col: metric_labels[price_col]
            }
        )

        st.plotly_chart(
            chart_layout(fig),
            use_container_width=True
        )

    # PRICE BOX PLOT

    with right:

        fig = px.box(
            filtered,
            x="market_name",
            y=price_col,
            title="Price Variation Across Markets",
            labels={
                "market_name": "Market",
                price_col: metric_labels[price_col]
            }
        )

        fig.update_layout(
            xaxis_tickangle=-45
        )

        st.plotly_chart(
            chart_layout(fig),
            use_container_width=True
        )

    # MONTHLY PRICE HEATMAP

    st.markdown(
        '<div class="section-title">Monthly Price Heatmap</div>',
        unsafe_allow_html=True
    )

    heat_data = filtered.copy()

    heat_data["month"] = (
        heat_data["date"].dt.to_period("M").astype(str)
    )

    heat_summary = (
        heat_data.groupby(
            ["market_name", "month"]
        )[price_col]
        .mean()
        .reset_index()
    )

    heat_pivot = heat_summary.pivot(
        index="market_name",
        columns="month",
        values=price_col
    )

    if not heat_pivot.empty:

        fig = px.imshow(
            heat_pivot,
            aspect="auto",
            color_continuous_scale="YlGn",
            labels={
                "x": "Month",
                "y": "Market",
                "color": metric_labels[price_col]
            },
            title="Market-wise Monthly Price Pattern"
        )

        st.plotly_chart(
            chart_layout(fig),
            use_container_width=True
        )


# ============================================================
# TAB 3: MARKET COMPARISON
# ============================================================

with compare:

    st.markdown(
        '<div class="section-title">Market Performance Comparison</div>',
        unsafe_allow_html=True
    )

    comparison = (
        filtered.groupby("market_name")
        .agg(
            average_price=(price_col, "mean"),
            minimum_price=("min_price", "mean"),
            maximum_price=("max_price", "mean"),
            average_quantity=("quantity", "mean"),
            total_quantity=("quantity", "sum"),
            records=("date", "count")
        )
        .reset_index()
    )

    comparison = comparison.sort_values(
        "average_price",
        ascending=False
    )

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            comparison,
            x="market_name",
            y="average_price",
            title="Average Price Comparison",
            color="average_price",
            color_continuous_scale="YlGn",
            labels={
                "market_name": "Market",
                "average_price": "Average Price"
            }
        )

        fig.update_layout(
            xaxis_tickangle=-45
        )

        st.plotly_chart(
            chart_layout(fig),
            use_container_width=True
        )

    with right:

        fig = px.bar(
            comparison.sort_values(
                "total_quantity",
                ascending=False
            ),
            x="market_name",
            y="total_quantity",
            title="Total Reported Quantity by Market",
            color="total_quantity",
            color_continuous_scale="Greens",
            labels={
                "market_name": "Market",
                "total_quantity": "Total Quantity"
            }
        )

        fig.update_layout(
            xaxis_tickangle=-45
        )

        st.plotly_chart(
            chart_layout(fig),
            use_container_width=True
        )

    # PRICE VS QUANTITY

    st.markdown(
        '<div class="section-title">Price vs Quantity Analysis</div>',
        unsafe_allow_html=True
    )

    fig = px.scatter(
        filtered,
        x="quantity",
        y=price_col,
        color="market_name",
        hover_data=["date"],
        title="Relationship Between Price and Quantity",
        labels={
            "quantity": "Reported Quantity",
            price_col: metric_labels[price_col],
            "market_name": "Market"
        }
    )

    st.plotly_chart(
        chart_layout(fig),
        use_container_width=True
    )

    # COMPARISON TABLE

    st.markdown(
        '<div class="section-title">Market Comparison Table</div>',
        unsafe_allow_html=True
    )

    st.dataframe(
        comparison.round(2),
        use_container_width=True,
        hide_index=True
    )

    # DOWNLOAD

    st.download_button(
        "Download Market Comparison CSV",
        data=comparison.to_csv(index=False).encode("utf-8"),
        file_name="market_comparison.csv",
        mime="text/csv"
    )

    # PERIOD A AND PERIOD B COMPARISON

    st.markdown("---")

    st.markdown(
        '<div class="section-title">Two-Period Price Comparison</div>',
        unsafe_allow_html=True
    )

    selected_comparison_market = st.selectbox(
        "Choose Market",
        sorted(filtered["market_name"].unique()),
        key="period_comparison_market"
    )

    period_data = filtered[
        filtered["market_name"] == selected_comparison_market
    ].copy()

    if len(period_data) >= 2:

        first_date = period_data["date"].min()
        last_date = period_data["date"].max()

        midpoint = first_date + (
            last_date - first_date
        ) / 2

        period_a = period_data[
            period_data["date"] <= midpoint
        ]

        period_b = period_data[
            period_data["date"] > midpoint
        ]

        if not period_a.empty and not period_b.empty:

            avg_a = period_a[price_col].mean()
            avg_b = period_b[price_col].mean()

            change = avg_b - avg_a

            percentage_change = (
                (change / avg_a) * 100
                if avg_a != 0
                else np.nan
            )

            c1, c2, c3 = st.columns(3)

            with c1:
                show_kpi(
                    "Period A Average",
                    format_number(avg_a)
                )

            with c2:
                show_kpi(
                    "Period B Average",
                    format_number(avg_b)
                )

            with c3:
                show_kpi(
                    "Price Change",
                    format_number(change),
                    f"{percentage_change:.2f}% change"
                    if pd.notna(percentage_change)
                    else "Percentage unavailable"
                )

            st.caption(
                f"Period A: {first_date:%d %b %Y} – "
                f"{period_a['date'].max():%d %b %Y}"
            )

            st.caption(
                f"Period B: {period_b['date'].min():%d %b %Y} – "
                f"{last_date:%d %b %Y}"
            )

        else:
            st.info(
                "Not enough records to compare both periods."
            )

    else:
        st.info(
            "At least two records are required for period comparison."
        )


# ============================================================
# TAB 4: RISK & STABILITY
# ============================================================

with risk:

    st.markdown(
        '<div class="section-title">Market Risk & Stability Analysis</div>',
        unsafe_allow_html=True
    )

    risk_summary = (
        filtered.groupby("market_name")[price_col]
        .agg(
            Average_Price="mean",
            Price_Std="std",
            Minimum_Price="min",
            Maximum_Price="max"
        )
        .reset_index()
    )

    risk_summary["Price_Std"] = (
        risk_summary["Price_Std"].fillna(0)
    )

    risk_summary["CV_Percentage"] = np.where(
        risk_summary["Average_Price"] != 0,
        (
            risk_summary["Price_Std"]
            / risk_summary["Average_Price"]
        ) * 100,
        np.nan
    )

    risk_summary["Price_Range"] = (
        risk_summary["Maximum_Price"]
        - risk_summary["Minimum_Price"]
    )

    risk_summary = risk_summary.sort_values(
        "CV_Percentage",
        ascending=True,
        na_position="last"
    )

    valid_risk = risk_summary.dropna(
        subset=["CV_Percentage"]
    )

    if not valid_risk.empty:

        stable_market = valid_risk.iloc[0]

        unstable_market = valid_risk.iloc[-1]

        c1, c2 = st.columns(2)

        with c1:
            show_kpi(
                "Most Stable Market",
                stable_market["market_name"],
                f"CV: {stable_market['CV_Percentage']:.2f}%"
            )

        with c2:
            show_kpi(
                "Highest Price Variability",
                unstable_market["market_name"],
                f"CV: {unstable_market['CV_Percentage']:.2f}%"
            )

    st.markdown("---")

    # VOLATILITY

    fig = px.bar(
        risk_summary.sort_values(
            "CV_Percentage",
            ascending=False
        ),
        x="market_name",
        y="CV_Percentage",
        color="CV_Percentage",
        color_continuous_scale="YlOrRd",
        title="Market Price Volatility (Coefficient of Variation)",
        labels={
            "market_name": "Market",
            "CV_Percentage": "CV (%)"
        }
    )

    fig.update_layout(
        xaxis_tickangle=-45
    )

    st.plotly_chart(
        chart_layout(fig),
        use_container_width=True
    )

    # RISK VS RETURN

    st.markdown(
        '<div class="section-title">Return vs Risk</div>',
        unsafe_allow_html=True
    )

    fig = px.scatter(
        risk_summary,
        x="CV_Percentage",
        y="Average_Price",
        size="Price_Range",
        color="market_name",
        hover_data=[
            "Minimum_Price",
            "Maximum_Price",
            "Price_Std"
        ],
        title="Market Average Price vs Price Variability",
        labels={
            "CV_Percentage": "Price Variability (CV %)",
            "Average_Price": "Average Price",
            "market_name": "Market"
        }
    )

    st.plotly_chart(
        chart_layout(fig),
        use_container_width=True
    )

    # RISK TABLE

    st.markdown(
        '<div class="section-title">Market Stability Ranking</div>',
        unsafe_allow_html=True
    )

    risk_display = risk_summary.round(2)

    st.dataframe(
        risk_display,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Risk & Stability Report",
        data=risk_summary.to_csv(index=False).encode("utf-8"),
        file_name="market_risk_stability.csv",
        mime="text/csv"
    )

    st.markdown("""
    <div class="small-note">
        <strong>Interpretation:</strong>
        Coefficient of Variation (CV) measures price variability
        relative to the average price. A lower CV indicates
        comparatively more stable historical prices.
        It does not guarantee future prices or farmer profitability.
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# TAB 5: DATA EXPLORER
# ============================================================

with explorer:

    st.markdown(
        '<div class="section-title">Explore Market Dataset</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Explore, search, filter and download the records "
        "currently selected in the sidebar."
    )

    # SEARCH

    search_text = st.text_input(
        "Search Market Name",
        placeholder="Enter market name..."
    )

    explorer_data = filtered.copy()

    if search_text:

        explorer_data = explorer_data[
            explorer_data["market_name"]
            .str.contains(
                search_text,
                case=False,
                na=False
            )
        ]

    # DATE SORTING

    sort_order = st.selectbox(
        "Sort Records",
        [
            "Latest First",
            "Oldest First",
            "Highest Price",
            "Lowest Price"
        ]
    )

    if sort_order == "Latest First":

        explorer_data = explorer_data.sort_values(
            "date",
            ascending=False
        )

    elif sort_order == "Oldest First":

        explorer_data = explorer_data.sort_values(
            "date",
            ascending=True
        )

    elif sort_order == "Highest Price":

        explorer_data = explorer_data.sort_values(
            price_col,
            ascending=False
        )

    else:

        explorer_data = explorer_data.sort_values(
            price_col,
            ascending=True
        )

    st.markdown(
        f"**Records displayed: {len(explorer_data):,}**"
    )

    st.dataframe(
        explorer_data,
        use_container_width=True,
        hide_index=True
    )

    # DOWNLOAD FILTERED DATA

    st.download_button(
        "Download Filtered Dataset CSV",
        data=explorer_data.to_csv(index=False).encode("utf-8"),
        file_name="filtered_tomato_market_data.csv",
        mime="text/csv"
    )

    # DATA SUMMARY

    st.markdown("---")

    st.markdown(
        '<div class="section-title">Dataset Summary</div>',
        unsafe_allow_html=True
    )

    summary = explorer_data.describe(
        include="all"
    ).transpose()

    st.dataframe(
        summary,
        use_container_width=True
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.markdown("""
<div style="
    text-align:center;
    color:#718276;
    font-size:0.78rem;
    padding:10px;
">

    Agricultural Market Intelligence |
    Tomato Market Analysis |
    Coimbatore, Tamil Nadu

    <br>

    Data-driven agricultural market insights

</div>
""", unsafe_allow_html=True)
