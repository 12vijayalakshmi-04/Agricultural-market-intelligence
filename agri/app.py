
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
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_FILE = DATA_DIR / "cleaned_tomato_data.csv"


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
# CUSTOM DESIGN
# ============================================================

st.markdown("""
<style>

:root {
    --green: #174b35;
    --lime: #a8c95a;
    --cream: #f5f7ed;
}

.stApp {
    background: #f5f7f2;
    color: #17251d;
}

[data-testid="stSidebar"] {
    background: #153d2c;
}

[data-testid="stSidebar"] * {
    color: #f4f7ed !important;
}

.main-title {
    font-size: 2rem;
    font-weight: 800;
    color: #173f2e;
    letter-spacing: -.5px;
}

.sub-title {
    color: #617467;
    font-size: .95rem;
    margin-top: -8px;
}

.section-title {
    font-size: 1.15rem;
    font-weight: 750;
    color: #1b4934;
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
    color: #68796d;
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
    color: #839086;
    font-size: .73rem;
    padding-top: 2px;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e2e9dc;
    padding: 12px 14px;
    border-radius: 12px;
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

/* TABLE */

div[data-testid="stDataFrame"] {
    border: 1px solid #e1e8dd;
    border-radius: 10px;
}

div.stButton > button {
    border-radius: 9px;
    font-weight: 650;
}

.small-note {
    color: #6e7c70;
    font-size: .8rem;
}

/* SIDEBAR INFORMATION CARDS */

[data-testid="stSidebar"] .sidebar-info-card {
    background: #f3f7ee;
    border: 1px solid #dce8d5;
    border-radius: 12px;
    padding: 13px;
    margin: 12px 0;
}

[data-testid="stSidebar"] .sidebar-info-card h4 {
    color: #174b35 !important;
    font-size: 1rem;
    margin: 0 0 10px 0;
}

[data-testid="stSidebar"] .sidebar-info-card p {
    color: #52675a !important;
    font-size: .78rem;
    margin: 5px 0;
}

[data-testid="stSidebar"] .sidebar-info-card strong {
    color: #174b35 !important;
}

[data-testid="stSidebar"] .sidebar-info-card .info-value {
    color: #174b35 !important;
    font-size: 1.15rem;
    font-weight: 800;
    margin-bottom: 8px;
}

[data-testid="stSidebar"] .sidebar-info-card .info-note {
    color: #68796d !important;
    font-size: .72rem;
    margin-top: 8px;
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
        "quantity"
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
# CHECK DATASET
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
        "Dataset loading failed. "
        "Check the CSV column names and file format."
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
        '🌱 Agricultural Market Intelligence'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sub-title">'
        'Tomato market analytics · Coimbatore district · Tamil Nadu'
        '</div>',
        unsafe_allow_html=True
    )

with header_right:

    st.markdown("**MARKET INSIGHTS**")
    st.caption("Data-driven exploration")

st.write("")


# ============================================================
# SIDEBAR FILTERS
# ============================================================

st.sidebar.markdown("## 🌿 Market Controls")

st.sidebar.caption(
    "Customize the dashboard using the filters below."
)

date_min = df["date"].min().date()
date_max = df["date"].max().date()

date_selection = st.sidebar.date_input(
    "Analysis period",
    value=(date_min, date_max),
    min_value=date_min,
    max_value=date_max,
)

if isinstance(date_selection, (tuple, list)) and len(date_selection) == 2:

    date_start, date_end = date_selection

elif isinstance(date_selection, (tuple, list)) and len(date_selection) == 1:

    date_start = date_end = date_selection[0]

else:

    date_start = date_end = date_selection


all_markets = sorted(
    df["market_name"].unique().tolist()
)

selected_markets = st.sidebar.multiselect(
    "Markets",
    all_markets,
    default=all_markets,
)

if not selected_markets:

    st.warning(
        "Select at least one market from the sidebar."
    )

    st.stop()


metric_choice = st.sidebar.selectbox(
    "Price metric",
    [
        "Modal price",
        "Minimum price",
        "Maximum price"
    ],
)

metric_map = {
    "Modal price": "modal_price",
    "Minimum price": "min_price",
    "Maximum price": "max_price",
}

price_col = metric_map[metric_choice]

if price_col not in df.columns:

    st.sidebar.warning(
        f"{metric_choice} is not available. Modal price is used."
    )

    price_col = "modal_price"
    metric_choice = "Modal price"


filtered = df[
    df["date"].dt.date.between(date_start, date_end)
    & df["market_name"].isin(selected_markets)
].copy()


if filtered.empty:

    st.warning(
        "No data matches the selected date and market filters."
    )

    st.stop()


# ============================================================
# SIDEBAR DATASET INFORMATION - UPDATED DESIGN
# ============================================================

st.sidebar.divider()

st.sidebar.markdown(
    f"""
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
    """,
    unsafe_allow_html=True
)


# ============================================================
# ABOUT THIS PROJECT - UPDATED DESIGN
# ============================================================

st.sidebar.markdown(
    """
    <div class="sidebar-info-card">

        <h4>🍅 About This Project</h4>

        <p>
            Agricultural Market Intelligence analyses
            historical tomato prices and reported quantities
            across Coimbatore markets.
        </p>

        <p>
            <strong>Commodity:</strong> Tomato
        </p>

        <p>
            <strong>Location:</strong> Coimbatore, Tamil Nadu
        </p>

        <p>
            <strong>Analysis:</strong> Price, quantity
            and market stability
        </p>

    </div>
    """,
    unsafe_allow_html=True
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

quantity_available = "quantity" in filtered.columns

avg_quantity = (
    filtered["quantity"].mean()
    if quantity_available
    else np.nan
)


def kpi(label, value, note):

    st.markdown(
        f"""
        <div class="kpi">

            <div class="kpi-label">
                {label}
            </div>

            <div class="kpi-value">
                {value}
            </div>

            <div class="kpi-note">
                {note}
            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# DASHBOARD TABS
# ============================================================

overview, trends, compare, risk, explorer = st.tabs([
    "▦ Overview",
    "⌁ Price Trends",
    "⇄ Market Comparison",
    "◈ Risk & Stability",
    "▤ Data Explorer"
])


# ============================================================
# TAB 1: OVERVIEW
# ============================================================

with overview:

    st.markdown(
        '<div class="section-title">'
        'Market at a glance'
        '</div>',
        unsafe_allow_html=True
    )

    a, b, c, d, e = st.columns(5)

    with a:
        kpi(
            "Average price",
            f"₹{avg_price:,.0f}",
            metric_choice
        )

    with b:
        kpi(
            "Median price",
            f"₹{median_price:,.0f}",
            "Selected records"
        )

    with c:
        kpi(
            "Highest price",
            f"₹{max_price:,.0f}",
            "Selected period"
        )

    with d:
        kpi(
            "Markets",
            f"{market_count}",
            "Included in analysis"
        )

    with e:
        kpi(
            "Data records",
            f"{record_count:,}",
            "After filters"
        )

    st.write("")

    left, right = st.columns([1.65, 1])

    # PRICE TREND

    with left:

        st.markdown(
            '<div class="section-title">'
            'Price movement over time'
            '</div>',
            unsafe_allow_html=True
        )

        daily = filtered.groupby(
            "date", as_index=False
        )[price_col].mean()

        fig = px.area(
            daily,
            x="date",
            y=price_col,
            color_discrete_sequence=["#6d9f45"],
            labels={
                "date": "Date",
                price_col: "Average price"
            },
        )

        fig.update_traces(
            line_width=2,
            fillcolor="rgba(139,184,83,.20)"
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
            use_container_width=True
        )

    # MARKET LEADERBOARD

    with right:

        st.markdown(
            '<div class="section-title">'
            'Market price leaderboard'
            '</div>',
            unsafe_allow_html=True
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
                "market_name": ""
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
            use_container_width=True
        )

    # MONTHLY MARKET PULSE

    st.markdown(
        '<div class="section-title">'
        'Monthly market pulse'
        '</div>',
        unsafe_allow_html=True
    )

    monthly = filtered.assign(
        month=filtered["date"].dt.to_period("M").astype(str)
    )

    monthly = monthly.groupby(
        "month",
        as_index=False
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
            line=dict(color="#174b35", width=3),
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
            side="right"
        ),
        legend=dict(
            orientation="h",
            y=1.12
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ============================================================
# TAB 2: PRICE TRENDS
# ============================================================

with trends:

    st.markdown(
        '<div class="section-title">'
        'Explore price behaviour'
        '</div>',
        unsafe_allow_html=True
    )

    x1, x2, x3 = st.columns(3)

    with x1:

        trend_market = st.selectbox(
            "Market",
            sorted(filtered["market_name"].unique()),
            key="trend_market"
        )

    with x2:

        frequency = st.selectbox(
            "Time aggregation",
            ["Daily", "Weekly", "Monthly"],
            index=0
        )

    with x3:

        smooth_window = st.slider(
            "Smoothing window",
            1,
            30,
            7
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

    trend = trend_source.groupby(
        "period",
        as_index=False
    )[price_col].mean()

    trend["moving_average"] = (
        trend[price_col]
        .rolling(smooth_window, min_periods=1)
        .mean()
    )

    show_average = st.checkbox(
        "Show moving average",
        value=True
    )

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=trend["period"],
            y=trend[price_col],
            mode="lines+markers",
            name=metric_choice,
            line=dict(color="#397c50", width=2),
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
                    dash="dash"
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
        use_container_width=True
    )

    # PRICE DISTRIBUTION

    st.markdown("**Price distribution**")

    dist_type = st.radio(
        "Distribution view",
        ["Box plot", "Violin plot", "Histogram"],
        horizontal=True
    )

    if dist_type == "Histogram":

        fig = px.histogram(
            trend_source,
            x=price_col,
            nbins=30,
            color_discrete_sequence=["#82a94e"]
        )

    elif dist_type == "Violin plot":

        fig = px.violin(
            trend_source,
            y=price_col,
            box=True,
            points="outliers",
            color_discrete_sequence=["#82a94e"]
        )

    else:

        fig = px.box(
            trend_source,
            y=price_col,
            points="outliers",
            color_discrete_sequence=["#82a94e"]
        )

    fig.update_layout(
        height=320,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ============================================================
# TAB 3: MARKET COMPARISON
# ============================================================

with compare:

    st.markdown(
        '<div class="section-title">'
        'Compare selected markets'
        '</div>',
        unsafe_allow_html=True
    )

    comparison_markets = st.multiselect(
        "Choose markets to compare",
        sorted(filtered["market_name"].unique()),
        default=sorted(
            filtered["market_name"].unique()
        )[:min(4, market_count)],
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
                "Average quantity"
            ],
        )

        if comparison_metric == "Average price":

            summary = comp.groupby(
                "market_name",
                as_index=False
            )[price_col].mean()

            value_col = price_col

        elif comparison_metric == "Median price":

            summary = comp.groupby(
                "market_name",
                as_index=False
            )[price_col].median()

            value_col = price_col

        elif comparison_metric == "Price standard deviation":

            summary = comp.groupby(
                "market_name",
                as_index=False
            )[price_col].std().fillna(0)

            value_col = price_col

        elif quantity_available:

            summary = comp.groupby(
                "market_name",
                as_index=False
            )["quantity"].mean()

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
                    "#2e6944"
                ],
                labels={
                    value_col: comparison_metric,
                    "market_name": ""
                },
            )

            fig.update_layout(
                height=max(350, 55 * len(summary)),
                coloraxis_showscale=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.dataframe(
                summary.round(2),
                use_container_width=True,
                hide_index=True
            )

        # PRICE VS QUANTITY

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
                    price_col: "Price"
                },
            )

            fig.update_layout(height=390)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            if len(scatter) > 2:

                corr = scatter[
                    ["quantity", price_col]
                ].corr().iloc[0, 1]

                st.metric(
                    "Overall price–quantity correlation in selection",
                    f"{corr:.3f}"
                )

        else:

            st.info(
                "Quantity column is not available, "
                "so the relationship chart cannot be displayed."
            )


# ============================================================
# TAB 4: RISK & STABILITY
# ============================================================

with risk:

    st.markdown(
        '<div class="section-title">'
        'Historical price risk and stability'
        '</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Volatility is calculated from selected historical "
        "records; it is not a forecast."
    )

    risk_table = filtered.groupby(
        "market_name"
    ).agg(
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
        na_position="last"
    )

    valid_risk = risk_table.dropna(
        subset=["CV_Percentage"]
    )

    if valid_risk.empty:

        st.warning(
            "Not enough price data to calculate market variability."
        )

    else:

        low_cv_market = valid_risk.iloc[0]["market_name"]

        high_cv_market = valid_risk.sort_values(
            "CV_Percentage",
            ascending=False
        ).iloc[0]["market_name"]

        r1, r2, r3 = st.columns(3)

        with r1:

            kpi(
                "Lowest variability",
                low_cv_market,
                "Lowest CV in selected data"
            )

        with r2:

            kpi(
                "Highest variability",
                high_cv_market,
                "Highest CV in selected data"
            )

        with r3:

            kpi(
                "Markets assessed",
                str(len(risk_table)),
                "Historical comparison"
            )

        # VARIABILITY CHART

        fig = px.bar(
            valid_risk.sort_values(
                "CV_Percentage",
                ascending=True
            ),
            x="CV_Percentage",
            y="market_name",
            orientation="h",
            color="CV_Percentage",
            text_auto=".1f",
            color_continuous_scale=[
                "#b8d58a",
                "#e3a33b",
                "#a84235"
            ],
            labels={
                "CV_Percentage": "Coefficient of variation (%)",
                "market_name": ""
            },
        )

        fig.update_layout(
            height=max(380, 38 * len(valid_risk)),
            coloraxis_showscale=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # RISK VS PRICE

        st.markdown(
            "**Risk-return style view**"
        )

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
                "Average_Price": "Average price"
            },
        )

        fig.update_traces(
            textposition="top center"
        )

        fig.update_layout(
            height=440,
            coloraxis_showscale=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # STABILITY TABLE

    st.markdown(
        "**Market stability table**"
    )

    st.dataframe(
        risk_table[
            [
                "market_name",
                "Average_Price",
                "Price_Std",
                "CV_Percentage",
                "Minimum_Price",
                "Maximum_Price",
                "Observations"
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
    )


# ============================================================
# TAB 5: DATA EXPLORER
# ============================================================

with explorer:

    st.markdown(
        '<div class="section-title">'
        'Explore and export the data'
        '</div>',
        unsafe_allow_html=True
    )

    search_text = st.text_input(
        "Search market name",
        placeholder="Type a market name..."
    )

    view = filtered.copy()

    if search_text:

        view = view[
            view["market_name"].str.contains(
                search_text,
                case=False,
                na=False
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
            "quantity"
        ]
        if c in available_columns
    ]

    chosen_columns = st.multiselect(
        "Columns to display",
        available_columns,
        default=default_columns,
    )

    if not chosen_columns:

        st.info(
            "Choose at least one column to display."
        )

    else:

        st.dataframe(
            view[chosen_columns].sort_values(
                "date",
                ascending=False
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
    )

    # DATA QUALITY

    st.markdown(
        "**Data quality snapshot**"
    )

    q1, q2, q3 = st.columns(3)

    with q1:

        st.metric(
            "Rows in current view",
            f"{len(view):,}"
        )

    with q2:

        st.metric(
            "Columns in current view",
            len(view.columns)
        )

    with q3:

        st.metric(
            "Missing cells",
            f"{int(view.isna().sum().sum()):,}"
        )

    st.dataframe(
        pd.DataFrame({
            "Column": view.columns,
            "Missing values": [
                int(view[c].isna().sum())
                for c in view.columns
            ],
            "Data type": [
                str(view[c].dtype)
                for c in view.columns
            ],
        }),
        use_container_width=True,
        hide_index=True,
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Agricultural Market Intelligence · "
    "Tomato · Coimbatore, Tamil Nadu"
)

st.warning(
    "Interpretation note: Prices and quantities are values "
    "reported in the source dataset. Confirm their units in "
    "the source documentation before operational or financial "
    "use. Historical price variability is not a guarantee of "
    "future performance or farmer profit. Reporting coverage "
    "may differ by market and date."
)
