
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
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_FILE = DATA_DIR / "cleaned_tomato_data.csv"

ASSET_DIR = BASE_DIR / "assets"
TOMATO_IMAGE = ASSET_DIR / "tomato_farm.png"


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
    10326: "Kangayam Uzhavar Sandhai",
}


# ============================================================
# STYLE
# ============================================================

st.markdown("""
<style>
:root {
    --green: #174b35;
    --lime: #a8c95a;
    --cream: #f5f7ed;
}

/* MAIN APP */
.stApp {
    background: #f5f7f2;
    color: #26352b;
}

/* SIDEBAR BACKGROUND */
[data-testid="stSidebar"] {
    background: #e5f0dc !important;
}

/* SIDEBAR NORMAL TEXT */
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stCaption,
[data-testid="stSidebar"] small {
    color: #263b2e !important;
    font-weight: 500;
}

/* SIDEBAR HEADINGS */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] h4 {
    color: #123d2a !important;
    font-weight: 800 !important;
}

/* SIDEBAR BRAND */
.sidebar-brand {
    background: #d1e4c5;
    border: 1px solid #b5d0a5;
    padding: 15px;
    border-radius: 13px;
    margin-bottom: 18px;
}

.sidebar-brand h2 {
    color: #FFFFFF !important;
    font-size: 2.0rem !important;
    font-weight: 1000 !important;
    margin: 0;
}

.sidebar-brand p {
    color: #263b2e !important;
    font-size: .8rem;
    margin: 5px 0 0 0;
}

/* SIDEBAR METRICS */
[data-testid="stSidebar"] [data-testid="stMetric"] {
    background: #f8fbf5;
    border: 1px solid #cbdcc2;
    padding: 12px;
    border-radius: 10px;
}

[data-testid="stSidebar"] [data-testid="stMetricLabel"] {
    color: #405548 !important;
}

[data-testid="stSidebar"] [data-testid="stMetricValue"] {
    color: #123d2a !important;
    font-weight: 800 !important;
}

/* SIDEBAR INPUTS */
[data-testid="stSidebar"] input {
    background: #ffffff !important;
    color: #263b2e !important;
    -webkit-text-fill-color: #263b2e !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: #ffffff !important;
    border-color: #b8cdb0 !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] span {
    color: #263b2e !important;
}

[data-testid="stSidebar"] [data-baseweb="tag"] {
    background: #d1e4c5 !important;
}

[data-testid="stSidebar"] [data-baseweb="tag"] span {
    color: #123d2a !important;
}

/* SIDEBAR DIVIDER */
[data-testid="stSidebar"] hr {
    border-color: #b8cdb0 !important;
}

/* MAIN HEADINGS */
.main-title {
    font-size: 2rem;
    font-weight: 800;
    color: #173f2e;
    letter-spacing: -.5px;
}

.sub-title {
    color: #52675a;
    font-size: .95rem;
    margin-top: -8px;
}

.section-title {
    font-size: 1.15rem;
    font-weight: 750;
    color: #ffffff;
    padding: .25rem 0 .4rem 0;
}

/* KPI CARDS */
.kpi {
    background: white;
    border: 1px solid #e2e9dc;
    border-left: 5px solid #86ad45;
    border-radius: 13px;
    padding: 15px 17px;
    min-height: 108px;
    box-shadow: 0 2px 9px rgba(20,60,35,.05);
}

.kpi-label {
    color: #52675a;
    font-size: .82rem;
    font-weight: 650;
}

.kpi-value {
    color: #173f2e;
    font-size: 1.55rem;
    font-weight: 800;
    padding-top: 5px;
}

.kpi-note {
    color: #52675a;
    font-size: .73rem;
    padding-top: 2px;
}

/* HERO */
.hero {
    border-radius: 16px;
    overflow: hidden;
    border: 1px solid #dce8d8;
    margin: 8px 0 18px 0;
}

.hero-caption {
    background: linear-gradient(90deg,#123f2b,#2d7047);
    color: white;
    padding: 10px 16px;
    font-weight: 650;
}

/* MAIN METRICS */
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e2e9dc;
    padding: 12px 14px;
    border-radius: 12px;
}

div[data-testid="stMetricLabel"] {
    color: #405548;
}

div[data-testid="stMetricValue"] {
    color: #173f2e;
    font-weight: 800;
}

/* TABS */
.stTabs [data-baseweb="tab-list"] {
    gap: 7px;
}

.stTabs [data-baseweb="tab"] {
    background: #e8eee2;
    border-radius: 9px 9px 0 0;
    padding: 10px 17px;
}

.stTabs [aria-selected="true"] {
    background: #1c593d !important;
    color: white !important;
}

/* TABLES AND BUTTONS */
div[data-testid="stDataFrame"] {
    border: 1px solid #e1e8dd;
    border-radius: 10px;
}

div.stButton > button {
    border-radius: 9px;
    font-weight: 650;
}

.small-note {
    color: #52675a;
    font-size: .8rem;
}
[data-testid="stSidebar"] .dataset-heading {
    color: #FFFFFF !important;
    font-size: 1.95rem !important;
    font-weight: 1000 !important;
}
</style>
""", unsafe_allow_html=True)



# ============================================================
# DATA LOADING
# ============================================================

@st.cache_data(show_spinner="Loading market dataset...")
def load_dataset(path):

    data = pd.read_csv(path)

    data.columns = (
        data.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )

    aliases = {
        "modalprice": "modal_price",
        "modal_rate": "modal_price",
        "minprice": "min_price",
        "minimum_price": "min_price",
        "maxprice": "max_price",
        "maximum_price": "max_price",
        "market": "market_id",
        "marketid": "market_id",
        "arrival": "quantity",
        "arrival_qty": "quantity",
        "arrival_quantity": "quantity",
        "quantity_arrivals": "quantity",
        "reported_date": "date",
    }

    for old, new in aliases.items():
        if old in data.columns and new not in data.columns:
            data.rename(columns={old: new}, inplace=True)

    required = ["date", "market_id", "modal_price"]

    missing = [c for c in required if c not in data.columns]

    if missing:
        raise ValueError(
            "Missing required columns: " + ", ".join(missing)
        )

    data["date"] = pd.to_datetime(
        data["date"], errors="coerce"
    )

    data["market_id"] = pd.to_numeric(
        data["market_id"], errors="coerce"
    )

    for col in [
        "modal_price",
        "min_price",
        "max_price",
        "quantity",
    ]:
        if col in data.columns:
            data[col] = pd.to_numeric(
                data[col], errors="coerce"
            )

    data = data.dropna(
        subset=["date", "market_id", "modal_price"]
    ).copy()

    data["market_id"] = data["market_id"].astype(int)

    data["market_name"] = data["market_id"].map(
        MARKET_NAMES
    )

    data["market_name"] = data["market_name"].fillna(
        "Market " + data["market_id"].astype(str)
    )

    data = data.sort_values(
        "date"
    ).reset_index(drop=True)

    return data


# ============================================================
# DATA VALIDATION
# ============================================================

if not DATA_DIR.exists():

    st.error(
        "The data folder was not found. "
        "Create agri/data/ and upload cleaned_tomato_data.csv."
    )

    st.code(
        "repository/\n"
        "└── agri/\n"
        "    ├── app.py\n"
        "    └── data/\n"
        "        └── cleaned_tomato_data.csv"
    )

    st.stop()


if not DATA_FILE.exists():

    st.error(
        "File not found: agri/data/cleaned_tomato_data.csv"
    )

    st.info(
        "Upload the cleaned dataset into the data folder."
    )

    st.stop()


try:
    df = load_dataset(DATA_FILE)

except Exception as exc:

    st.error(
        "Dataset loading failed. Check the CSV columns and format."
    )

    st.exception(exc)
    st.stop()


if df.empty:

    st.error("The CSV contains no usable records.")
    st.stop()


# ============================================================
# HEADER
# ============================================================

header_left, header_right = st.columns([4, 1])

with header_left:

    st.markdown(
        '<div class="main-title">'
        '🍅 Agricultural Market Intelligence'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="sub-title">'
        'Tomato market analytics · Coimbatore district · Tamil Nadu'
        '</div>',
        unsafe_allow_html=True,
    )

with header_right:

    st.markdown("**MARKET INSIGHTS**")
    st.caption("Data-driven exploration")


st.write("")


if TOMATO_IMAGE.exists():

    st.markdown(
        '<div class="hero">',
        unsafe_allow_html=True,
    )

    st.image(
        str(TOMATO_IMAGE),
        use_container_width=True,
    )

    st.markdown(
        '<div class="hero-caption">'
        '🍅 Tomato Market Analytics · Coimbatore District · '
        'Explore price movement, compare markets and study historical stability'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '</div>',
        unsafe_allow_html=True,
    )


# ============================================================
# SIDEBAR FILTERS
# ============================================================

st.sidebar.markdown("""
<div class="sidebar-brand">
    <h2>🍅 Tomato Intelligence</h2>
    <p>Coimbatore Market Analytics</p>
    <p>Explore • Compare • Analyse</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown(
    """
    <h3 style="
        color: white !important;
        font-weight: 800;
    ">
        📊 Dataset Information
    </h3>
    """,
    unsafe_allow_html=True
)

st.sidebar.caption(
    "Customize your market analysis."
)


# DATE FILTER

st.sidebar.markdown("### 📅 Analysis Period")

date_min = df["date"].min().date()
date_max = df["date"].max().date()

date_selection = st.sidebar.date_input(
    "Select date range",
    value=(date_min, date_max),
    min_value=date_min,
    max_value=date_max,
    format="DD/MM/YYYY",
    key="main_date_filter",
)

if (
    isinstance(date_selection, (tuple, list))
    and len(date_selection) == 2
):

    date_start, date_end = date_selection

elif (
    isinstance(date_selection, (tuple, list))
    and len(date_selection) == 1
):

    date_start = date_end = date_selection[0]

else:

    date_start = date_end = date_selection


st.sidebar.divider()


# MARKET FILTER

st.sidebar.markdown("### 📍 Market Selection")

all_markets = sorted(
    df["market_name"].dropna().unique().tolist()
)

selected_markets = st.sidebar.multiselect(
    "Choose markets",
    options=all_markets,
    default=all_markets,
    key="main_market_filter",
)

st.sidebar.caption(
    f"Selected: {len(selected_markets)} / {len(all_markets)} markets"
)


st.sidebar.divider()


# PRICE METRIC FILTER

st.sidebar.markdown("### 💰 Price Analysis")

metric_options = {
    "Modal price": "modal_price",
    "Minimum price": "min_price",
    "Maximum price": "max_price",
}

available_metrics = [
    label
    for label, column in metric_options.items()
    if column in df.columns
]

metric_choice = st.sidebar.selectbox(
    "Choose price metric",
    options=available_metrics,
    index=0,
    key="main_price_metric",
)

price_col = metric_options[metric_choice]


st.sidebar.divider()


# FILTER DATA

if not selected_markets:

    st.warning("Please select at least one market.")
    st.stop()


filtered = df[
    df["date"].dt.date.between(date_start, date_end)
    & df["market_name"].isin(selected_markets)
].copy()


if filtered.empty:

    st.warning(
        "No data matches the selected date and market filters."
    )

    st.stop()


# SIDEBAR DATASET INFORMATION


st.sidebar.markdown("""
<style>
[data-testid="stSidebar"] .dataset-card {
    background-color: #174b35;
    color:  white !important;
    padding: 18px;
    border-radius: 12px;
    margin-bottom: 15px;
}

[data-testid="stSidebar"] .dataset-card * {
    color: #ffffff !important;
}

[data-testid="stSidebar"] .dataset-card hr {
    border-color: #ffffff;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.markdown("""
<div class="dataset-card">
    <h3>📊 Dataset Information</h3>
</div>
""", unsafe_allow_html=True)

st.sidebar.metric("Original Records", f"{len(df):,}")
st.sidebar.metric("Filtered Records", f"{len(filtered):,}")
st.sidebar.metric("Selected Markets", filtered["market_name"].nunique())

st.sidebar.caption(
    f"Dataset coverage: {date_min:%d %b %Y} – {date_max:%d %b %Y}"
)

st.sidebar.caption(
    f"Selected period: {date_start:%d %b %Y} – {date_end:%d %b %Y}"
)

st.sidebar.divider()

st.sidebar.markdown("### 🍅 About This Project")

st.sidebar.caption(
    "Agricultural Market Intelligence analyses historical "
    "tomato prices and reported quantities across Coimbatore markets."
)

if TOMATO_IMAGE.exists():
    st.sidebar.image(
        str(TOMATO_IMAGE),
        use_container_width=True,
        caption="Tomato market analytics",
    )

# ============================================================
# SUMMARY VALUES
# ============================================================

avg_price = filtered[price_col].mean()
median_price = filtered[price_col].median()
max_price = filtered[price_col].max()
min_price = filtered[price_col].min()

market_count = filtered["market_name"].nunique()
record_count = len(filtered)

quantity_available = (
    "quantity" in filtered.columns
    and filtered["quantity"].notna().any()
)

avg_quantity = (
    filtered["quantity"].mean()
    if quantity_available
    else np.nan
)


def kpi(label, value, note):

    st.markdown(
        f'<div class="kpi">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-note">{note}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


# ============================================================
# TABS
# ============================================================

overview, trends, compare, risk, explorer = st.tabs([
    "▦ Overview",
    "⌁ Price Trends",
    "⇄ Market Comparison",
    "◈ Risk & Stability",
    "▤ Data Explorer",
])


# ============================================================
# OVERVIEW
# ============================================================

with overview:

    st.markdown(
        '<div class="section-title">Market at a glance</div>',
        unsafe_allow_html=True,
    )

    a, b, c, d, e = st.columns(5)

    with a:
        kpi(
            "Average price",
            f"₹{avg_price:,.0f}",
            metric_choice,
        )

    with b:
        kpi(
            "Median price",
            f"₹{median_price:,.0f}",
            "Selected records",
        )

    with c:
        kpi(
            "Highest price",
            f"₹{max_price:,.0f}",
            "Selected period",
        )

    with d:
        kpi(
            "Markets",
            f"{market_count}",
            "Included in analysis",
        )

    with e:
        kpi(
            "Data records",
            f"{record_count:,}",
            "After filters",
        )


    st.write("")

    left, right = st.columns([1.65, 1])


    # PRICE MOVEMENT

    with left:

        st.markdown(
            '<div class="section-title">'
            'Price movement over time'
            '</div>',
            unsafe_allow_html=True,
        )

        daily = (
            filtered.groupby("date", as_index=False)[price_col]
            .mean()
        )

        fig = px.area(
            daily,
            x="date",
            y=price_col,
            color_discrete_sequence=["#6d9f45"],
            labels={
                "date": "Date",
                price_col: "Average price",
            },
        )

        fig.update_traces(
            line_width=2,
            fillcolor="rgba(139,184,83,.20)",
        )

        fig.update_layout(
            height=340,
            margin=dict(l=10, r=10, t=20, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )


    # MARKET LEADERBOARD

    with right:

        st.markdown(
            '<div class="section-title">'
            'Market price leaderboard'
            '</div>',
            unsafe_allow_html=True,
        )

        leaderboard = (
            filtered.groupby("market_name")[price_col]
            .mean()
            .sort_values(ascending=False)
            .head(8)
            .reset_index()
        )

        fig = px.bar(
            leaderboard.sort_values(price_col),
            x=price_col,
            y="market_name",
            orientation="h",
            text_auto=".0f",
            color_discrete_sequence=["#477e4c"],
            labels={
                price_col: "Average price",
                "market_name": "",
            },
        )

        fig.update_layout(
            height=340,
            margin=dict(l=5, r=10, t=20, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )


    # MONTHLY MARKET PULSE

    st.markdown(
        '<div class="section-title">Monthly market pulse</div>',
        unsafe_allow_html=True,
    )

    monthly = filtered.assign(
        month=filtered["date"].dt.to_period("M").astype(str)
    )

    monthly = monthly.groupby(
        "month",
        as_index=False,
    ).agg(
        average_price=(price_col, "mean"),
        records=(price_col, "size"),
    )

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=monthly["month"],
            y=monthly["records"],
            name="Records",
            marker_color="#b4cb75",
            opacity=.65,
            yaxis="y",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=monthly["month"],
            y=monthly["average_price"],
            name="Average price",
            mode="lines+markers",
            line=dict(
                color="#174b35",
                width=3,
            ),
            yaxis="y2",
        )
    )

    fig.update_layout(
        height=320,
        margin=dict(l=10, r=10, t=25, b=10),
        yaxis=dict(title="Number of records"),
        yaxis2=dict(
            title="Average price",
            overlaying="y",
            side="right",
        ),
        legend=dict(
            orientation="h",
            y=1.12,
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


# ============================================================
# PRICE TRENDS
# ============================================================

with trends:

    st.markdown(
        '<div class="section-title">'
        'Explore price behaviour'
        '</div>',
        unsafe_allow_html=True,
    )

    x1, x2, x3 = st.columns(3)

    available_trend_markets = sorted(
        filtered["market_name"].unique()
    )

    with x1:

        trend_market = st.selectbox(
            "Market",
            available_trend_markets,
            key="trend_market",
        )

    with x2:

        frequency = st.selectbox(
            "Time aggregation",
            ["Daily", "Weekly", "Monthly"],
            index=0,
            key="trend_frequency",
        )

    with x3:

        smooth_window = st.slider(
            "Smoothing window",
            1,
            30,
            7,
            key="smooth_window",
        )


    trend_source = filtered[
        filtered["market_name"] == trend_market
    ].copy()


    if frequency == "Weekly":

        trend_source["period"] = (
            trend_source["date"]
            .dt.to_period("W")
            .dt.start_time
        )

    elif frequency == "Monthly":

        trend_source["period"] = (
            trend_source["date"]
            .dt.to_period("M")
            .dt.start_time
        )

    else:

        trend_source["period"] = (
            trend_source["date"].dt.floor("D")
        )


    trend = (
        trend_source.groupby("period", as_index=False)[price_col]
        .mean()
        .sort_values("period")
    )

    trend["moving_average"] = (
        trend[price_col]
        .rolling(smooth_window, min_periods=1)
        .mean()
    )


    show_average = st.checkbox(
        "Show moving average",
        value=True,
        key="show_moving_average",
    )


    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=trend["period"],
            y=trend[price_col],
            mode="lines+markers",
            name=metric_choice,
            line=dict(
                color="#397c50",
                width=2,
            ),
        )
    )


    if show_average:

        fig.add_trace(
            go.Scatter(
                x=trend["period"],
                y=trend["moving_average"],
                mode="lines",
                name=f"Moving average ({smooth_window})",
                line=dict(
                    color="#e1a52d",
                    width=3,
                    dash="dash",
                ),
            )
        )


    fig.update_layout(
        height=440,
        hovermode="x unified",
        xaxis_title="Date",
        yaxis_title="Price (API reported)",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


    # DATE PERIOD COMPARISON

    st.markdown("**Compare two date periods**")

    st.caption(
        "Compare the selected market's average price across "
        "two independently selected date periods."
    )

    compare_dates = st.checkbox(
        "Enable date-period comparison",
        value=False,
        key="enable_period_compare",
    )


    if compare_dates:

        period_a, period_b = st.columns(2)

        with period_a:

            st.markdown("**Period A**")

            period_a_dates = st.date_input(
                "Period A dates",
                value=(date_start, date_end),
                min_value=date_min,
                max_value=date_max,
                key="period_a_dates",
            )

        with period_b:

            st.markdown("**Period B**")

            period_b_dates = st.date_input(
                "Period B dates",
                value=(date_min, date_min),
                min_value=date_min,
                max_value=date_max,
                key="period_b_dates",
            )


        if (
            isinstance(period_a_dates, (tuple, list))
            and len(period_a_dates) == 2
            and isinstance(period_b_dates, (tuple, list))
            and len(period_b_dates) == 2
        ):

            a_start, a_end = period_a_dates
            b_start, b_end = period_b_dates

            # Compare periods within the selected markets.
            # This comparison can use dates outside the main
            # date filter, but only for the selected trend market.

            period_a_df = df[
                (df["market_name"] == trend_market)
                & df["date"].dt.date.between(a_start, a_end)
            ]

            period_b_df = df[
                (df["market_name"] == trend_market)
                & df["date"].dt.date.between(b_start, b_end)
            ]


            if (
                not period_a_df.empty
                and not period_b_df.empty
            ):

                a_mean = period_a_df[price_col].mean()
                b_mean = period_b_df[price_col].mean()

                delta = a_mean - b_mean

                pct = (
                    delta / b_mean * 100
                    if b_mean
                    else np.nan
                )

                p1, p2, p3 = st.columns(3)

                p1.metric(
                    "Period A average",
                    f"₹{a_mean:,.2f}",
                )

                p2.metric(
                    "Period B average",
                    f"₹{b_mean:,.2f}",
                )

                p3.metric(
                    "Difference (A − B)",
                    f"₹{delta:,.2f}",
                    f"{pct:+.1f}%" if pd.notna(pct) else None,
                )


                period_summary = pd.DataFrame({
                    "Period": ["Period A", "Period B"],
                    "Average price": [a_mean, b_mean],
                    "Records": [
                        len(period_a_df),
                        len(period_b_df),
                    ],
                })


                fig = px.bar(
                    period_summary,
                    x="Period",
                    y="Average price",
                    color="Period",
                    text_auto=".2f",
                    color_discrete_sequence=[
                        "#229954",
                        "#e69a24",
                    ],
                )

                fig.update_layout(
                    height=300,
                    showlegend=False,
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                )

            else:

                st.info(
                    "One of the selected periods has no records "
                    "for this market."
                )

        else:

            st.info(
                "Select a start and end date for both periods."
            )


    # PRICE DISTRIBUTION

    st.markdown("**Price distribution**")

    dist_type = st.radio(
        "Distribution view",
        ["Box plot", "Violin plot", "Histogram"],
        horizontal=True,
        key="distribution_type",
    )


    if dist_type == "Histogram":

        fig = px.histogram(
            trend_source,
            x=price_col,
            nbins=30,
            color_discrete_sequence=["#82a94e"],
        )

    elif dist_type == "Violin plot":

        fig = px.violin(
            trend_source,
            y=price_col,
            box=True,
            points="outliers",
            color_discrete_sequence=["#82a94e"],
        )

    else:

        fig = px.box(
            trend_source,
            y=price_col,
            points="outliers",
            color_discrete_sequence=["#82a94e"],
        )


    fig.update_layout(
        height=320,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


# ============================================================
# MARKET COMPARISON
# ============================================================

with compare:

    st.markdown(
        '<div class="section-title">'
        'Compare selected markets'
        '</div>',
        unsafe_allow_html=True,
    )


    available_comparison_markets = sorted(
        filtered["market_name"].unique()
    )


    default_comparison = available_comparison_markets[
        :min(4, len(available_comparison_markets))
    ]


    comparison_markets = st.multiselect(
        "Choose markets to compare",
        available_comparison_markets,
        default=default_comparison,
        key="compare_markets",
    )


    if len(comparison_markets) < 2:

        st.info(
            "Select at least two markets to compare."
        )

    else:

        comp = filtered[
            filtered["market_name"].isin(comparison_markets)
        ].copy()


        comparison_metric = st.selectbox(
            "Comparison metric",
            [
                "Average price",
                "Median price",
                "Price standard deviation",
                "Average quantity",
            ],
            key="comparison_metric",
        )


        if comparison_metric == "Average price":

            summary = (
                comp.groupby("market_name", as_index=False)[price_col]
                .mean()
            )

            value_col = price_col


        elif comparison_metric == "Median price":

            summary = (
                comp.groupby("market_name", as_index=False)[price_col]
                .median()
            )

            value_col = price_col


        elif comparison_metric == "Price standard deviation":

            summary = (
                comp.groupby("market_name", as_index=False)[price_col]
                .std()
                .fillna(0)
            )

            value_col = price_col


        elif quantity_available:

            summary = (
                comp.groupby("market_name", as_index=False)["quantity"]
                .mean()
            )

            value_col = "quantity"


        else:

            summary = pd.DataFrame()
            value_col = None

            st.warning(
                "Quantity is not available in this dataset."
            )


        if not summary.empty:

            fig = px.bar(
                summary.sort_values(value_col),
                x=value_col,
                y="market_name",
                orientation="h",
                color=value_col,
                text_auto=".2f",
                color_continuous_scale=[
                    "#dce8b8",
                    "#2e6944",
                ],
                labels={
                    value_col: comparison_metric,
                    "market_name": "",
                },
            )

            fig.update_layout(
                height=max(350, 55 * len(summary)),
                coloraxis_showscale=False,
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
            )

            st.dataframe(
                summary.round(2),
                use_container_width=True,
                hide_index=True,
            )


        # MULTI-MARKET TREND

        st.markdown(
            "**Multi-market price trend comparison**"
        )

        trend_compare = (
            comp.groupby(
                ["date", "market_name"],
                as_index=False,
            )[price_col].mean()
        )

        trend_fig = px.line(
            trend_compare,
            x="date",
            y=price_col,
            color="market_name",
            markers=False,
            labels={
                "date": "Date",
                price_col: "Average price",
                "market_name": "Market",
            },
        )

        trend_fig.update_layout(
            height=390,
            hovermode="x unified",
        )

        st.plotly_chart(
            trend_fig,
            use_container_width=True,
        )


        # PRICE AND QUANTITY RELATIONSHIP

        st.markdown(
            "**Price vs quantity relationship**"
        )

        if quantity_available:

            scatter = comp.dropna(
                subset=["quantity", price_col]
            )

            fig = px.scatter(
                scatter,
                x="quantity",
                y=price_col,
                color="market_name",
                hover_data=["date"],
                opacity=.65,
                labels={
                    "quantity": "Reported quantity",
                    price_col: "Price",
                },
            )

            fig.update_layout(height=390)

            st.plotly_chart(
                fig,
                use_container_width=True,
            )


            if len(scatter) > 2:

                corr = scatter[
                    ["quantity", price_col]
                ].corr().iloc[0, 1]

                st.metric(
                    "Overall price–quantity correlation in selection",
                    f"{corr:.3f}",
                )

        else:

            st.info(
                "Quantity is not available, so the relationship "
                "chart cannot be displayed."
            )


# ============================================================
# RISK & STABILITY
# ============================================================

with risk:

    st.markdown(
        '<div class="section-title">'
        'Historical price risk and stability'
        '</div>',
        unsafe_allow_html=True,
    )

    st.caption(
        "Volatility is calculated from the selected historical "
        "records; it is not a forecast."
    )


    risk_table = filtered.groupby("market_name").agg(
        Average_Price=(price_col, "mean"),
        Price_Std=(price_col, "std"),
        Minimum_Price=(price_col, "min"),
        Maximum_Price=(price_col, "max"),
        Observations=(price_col, "count"),
    ).reset_index()


    risk_table["Price_Std"] = (
        risk_table["Price_Std"].fillna(0)
    )


    risk_table["CV_Percentage"] = np.where(
        risk_table["Average_Price"] != 0,
        (
            risk_table["Price_Std"]
            / risk_table["Average_Price"]
            * 100
        ),
        np.nan,
    )


    risk_table = risk_table.sort_values(
        "CV_Percentage",
        na_position="last",
    )


    valid_risk = risk_table.dropna(
        subset=["CV_Percentage"]
    )


    if valid_risk.empty:

        st.info(
            "Not enough price variation data to calculate market stability."
        )

    else:

        low_cv_market = valid_risk.iloc[0]["market_name"]

        high_cv_market = (
            valid_risk.sort_values(
                "CV_Percentage",
                ascending=False,
            ).iloc[0]["market_name"]
        )


        r1, r2, r3 = st.columns(3)

        with r1:

            kpi(
                "Lowest variability",
                low_cv_market,
                "Lowest CV in selected data",
            )

        with r2:

            kpi(
                "Highest variability",
                high_cv_market,
                "Highest CV in selected data",
            )

        with r3:

            kpi(
                "Markets assessed",
                str(len(risk_table)),
                "Historical comparison",
            )


        # VOLATILITY CHART

        fig = px.bar(
            valid_risk.sort_values("CV_Percentage"),
            x="CV_Percentage",
            y="market_name",
            orientation="h",
            color="CV_Percentage",
            text_auto=".1f",
            color_continuous_scale=[
                "#b8d58a",
                "#e3a33b",
                "#a84235",
            ],
            labels={
                "CV_Percentage": "Coefficient of variation (%)",
                "market_name": "",
            },
        )

        fig.update_layout(
            height=max(380, 38 * len(valid_risk)),
            coloraxis_showscale=False,
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )


        # RISK RETURN VIEW

        st.markdown("**Risk-return style view**")

        fig = px.scatter(
            valid_risk,
            x="CV_Percentage",
            y="Average_Price",
            size="Observations",
            color="Average_Price",
            hover_name="market_name",
            text="market_name",
            color_continuous_scale="YlGn",
            labels={
                "CV_Percentage": "Price variability (CV %)",
                "Average_Price": "Average price",
            },
        )

        fig.update_traces(
            textposition="top center"
        )

        fig.update_layout(
            height=440,
            coloraxis_showscale=False,
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )


    # MONTHLY HEATMAP

    st.markdown("**Monthly price pattern heatmap**")

    heat = filtered.copy()

    heat["month_name"] = (
        heat["date"].dt.month_name().str[:3]
    )

    month_order = [
        "Jan", "Feb", "Mar", "Apr",
        "May", "Jun", "Jul", "Aug",
        "Sep", "Oct", "Nov", "Dec",
    ]

    heat["month_name"] = pd.Categorical(
        heat["month_name"],
        categories=month_order,
        ordered=True,
    )


    heat_data = heat.pivot_table(
        index="market_name",
        columns="month_name",
        values=price_col,
        aggfunc="mean",
        observed=False,
    )


    if not heat_data.empty:

        heat_fig = px.imshow(
            heat_data,
            aspect="auto",
            color_continuous_scale="YlGn",
            labels={
                "x": "Month",
                "y": "Market",
                "color": "Average price",
            },
        )

        heat_fig.update_layout(
            height=max(350, 32 * len(heat_data))
        )

        st.plotly_chart(
            heat_fig,
            use_container_width=True,
        )


    # STABILITY TABLE

    st.markdown("**Market stability table**")

    st.dataframe(
        risk_table[
            [
                "market_name",
                "Average_Price",
                "Price_Std",
                "CV_Percentage",
                "Minimum_Price",
                "Maximum_Price",
                "Observations",
            ]
        ].round(2),
        use_container_width=True,
        hide_index=True,
    )


    st.download_button(
        "Download risk analysis CSV",
        risk_table.to_csv(
            index=False
        ).encode("utf-8"),
        "market_risk_analysis.csv",
        "text/csv",
        key="download_risk_csv",
    )


# ============================================================
# DATA EXPLORER
# ============================================================

with explorer:

    st.markdown(
        '<div class="section-title">'
        'Explore and export the data'
        '</div>',
        unsafe_allow_html=True,
    )


    search_text = st.text_input(
        "Search market name",
        placeholder="Type a market name...",
        key="explorer_search",
    )


    view = filtered.copy()


    if search_text:

        view = view[
            view["market_name"].str.contains(
                search_text,
                case=False,
                na=False,
            )
        ]


    available_columns = view.columns.tolist()


    default_columns = [
        c for c in [
            "date",
            "market_name",
            "market_id",
            "min_price",
            "max_price",
            "modal_price",
            "quantity",
        ]
        if c in available_columns
    ]


    chosen_columns = st.multiselect(
        "Columns to display",
        available_columns,
        default=default_columns,
        key="explorer_columns",
    )


    if not chosen_columns:

        st.info(
            "Choose at least one column to display."
        )

    else:

        st.dataframe(
            view[chosen_columns].sort_values(
                "date",
                ascending=False,
            ),
            use_container_width=True,
            height=440,
            hide_index=True,
        )


    # DOWNLOAD FILTERED DATA

    st.download_button(
        "⬇ Download filtered records",
        view.to_csv(
            index=False
        ).encode("utf-8"),
        "tomato_market_filtered_data.csv",
        "text/csv",
        use_container_width=True,
        key="download_filtered_data",
    )


    # DATA QUALITY

    st.markdown("**Data quality snapshot**")

    q1, q2, q3 = st.columns(3)

    with q1:

        st.metric(
            "Rows in current view",
            f"{len(view):,}",
        )

    with q2:

        st.metric(
            "Columns in current view",
            len(view.columns),
        )

    with q3:

        st.metric(
            "Missing cells",
            f"{int(view.isna().sum().sum()):,}",
        )


    quality_table = pd.DataFrame({
        "Column": view.columns,
        "Missing values": [
            int(view[c].isna().sum())
            for c in view.columns
        ],
        "Data type": [
            str(view[c].dtype)
            for c in view.columns
        ],
    })


    st.dataframe(
        quality_table,
        use_container_width=True,
        hide_index=True,
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Agricultural Market Intelligence · Tomato · "
    "Coimbatore, Tamil Nadu"
)

st.warning(
    "Interpretation note: Prices and quantities are values "
    "reported in the source dataset. Confirm their units in "
    "the source documentation before operational or financial "
    "use. Historical price variability is not a guarantee of "
    "future performance or farmer profit. Reporting coverage "
    "may differ by market and date."
)
