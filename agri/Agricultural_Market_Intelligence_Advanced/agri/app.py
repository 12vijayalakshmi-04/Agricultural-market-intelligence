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

# -------------------- STYLE --------------------
st.markdown("""
<style>
:root { --green:#174b35; --lime:#a8c95a; --cream:#f5f7ed; }
.stApp { background: #f5f7f2; color: #17251d; }
[data-testid="stSidebar"] { background: #153d2c; }
[data-testid="stSidebar"] * { color: #f4f7ed !important; }
.main-title { font-size: 2rem; font-weight: 800; color:#173f2e; letter-spacing:-.5px; }
.sub-title { color:#617467; font-size:.95rem; margin-top:-8px; }
.section-title { font-size:1.15rem; font-weight:750; color:#1b4934; padding: .25rem 0 .4rem 0; }
.kpi { background: white; border:1px solid #e2e9dc; border-left:5px solid #86ad45;
       border-radius:13px; padding:15px 17px; min-height:108px; box-shadow:0 2px 9px rgba(20,60,35,.05); }
.kpi-label { color:#68796d; font-size:.82rem; font-weight:650; }
.kpi-value { color:#173f2e; font-size:1.55rem; font-weight:800; padding-top:5px; }
.kpi-note { color:#839086; font-size:.73rem; padding-top:2px; }
.kpi:nth-of-type(1) { border-left-color:#1f9d55; }
.kpi:nth-of-type(2) { border-left-color:#f59e0b; }
.kpi:nth-of-type(3) { border-left-color:#1687d9; }
.kpi:nth-of-type(4) { border-left-color:#8b5cf6; }
.kpi:nth-of-type(5) { border-left-color:#0f9f91; }
.hero { border-radius:16px; overflow:hidden; border:1px solid #dce8d8; margin: 8px 0 18px 0; }
.hero-caption { background:linear-gradient(90deg,#123f2b,#2d7047); color:white; padding:10px 16px; font-weight:650; }
div[data-testid="stMetric"] { background:white; border:1px solid #e2e9dc; padding:12px 14px; border-radius:12px; }
.stTabs [data-baseweb="tab-list"] { gap:7px; }
.stTabs [data-baseweb="tab"] { background:#e8eee2; border-radius:9px 9px 0 0; padding:10px 17px; }
.stTabs [aria-selected="true"] { background:#1c593d !important; color:white !important; }
div[data-testid="stDataFrame"] { border:1px solid #e1e8dd; border-radius:10px; }
div.stButton > button { border-radius:9px; font-weight:650; }
.small-note { color:#6e7c70; font-size:.8rem; }
</style>
""", unsafe_allow_html=True)

# -------------------- DATA --------------------
@st.cache_data(show_spinner="Loading market dataset...")
def load_dataset(path):
    data = pd.read_csv(path)
    data.columns = (
        data.columns.astype(str).str.strip().str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )
    aliases = {
        "modalprice": "modal_price", "modal_rate": "modal_price",
        "minprice": "min_price", "minimum_price": "min_price",
        "maxprice": "max_price", "maximum_price": "max_price",
        "market": "market_id", "marketid": "market_id",
        "arrival": "quantity", "arrival_qty": "quantity",
        "arrival_quantity": "quantity", "quantity_arrivals": "quantity",
        "reported_date": "date",
    }
    for old, new in aliases.items():
        if old in data.columns and new not in data.columns:
            data.rename(columns={old: new}, inplace=True)

    required = ["date", "market_id", "modal_price"]
    missing = [c for c in required if c not in data.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))

    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data["market_id"] = pd.to_numeric(data["market_id"], errors="coerce")
    for col in ["modal_price", "min_price", "max_price", "quantity"]:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")

    data = data.dropna(subset=["date", "market_id", "modal_price"]).copy()
    data["market_id"] = data["market_id"].astype(int)
    data["market_name"] = data["market_id"].map(MARKET_NAMES)
    data["market_name"] = data["market_name"].fillna(
        "Market " + data["market_id"].astype(str)
    )
    data = data.sort_values("date").reset_index(drop=True)
    return data

if not DATA_DIR.exists():
    st.error("The data folder was not found. Create agri/data/ in GitHub and upload cleaned_tomato_data.csv.")
    st.code("repository/\n└── agri/\n    ├── app.py\n    └── data/\n        └── cleaned_tomato_data.csv")
    st.stop()

if not DATA_FILE.exists():
    st.error("File not found: agri/data/cleaned_tomato_data.csv")
    st.info("Upload the cleaned dataset into the data folder. Do not create folders from app.py.")
    st.stop()

try:
    df = load_dataset(DATA_FILE)
except Exception as exc:
    st.error("Dataset loading failed. Check the CSV column names and file format.")
    st.exception(exc)
    st.stop()

if df.empty:
    st.error("The CSV contains no usable records.")
    st.stop()

# -------------------- HEADER --------------------
header_left, header_right = st.columns([4, 1])
with header_left:
    st.markdown('<div class="main-title">🌱 Agricultural Market Intelligence</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Tomato market analytics · Coimbatore district · Tamil Nadu</div>', unsafe_allow_html=True)
with header_right:
    st.markdown("**MARKET INSIGHTS**")
    st.caption("Data-driven exploration")

st.write("")
if TOMATO_IMAGE.exists():
    st.markdown('<div class="hero">', unsafe_allow_html=True)
    st.image(str(TOMATO_IMAGE), use_container_width=True)
    st.markdown(
        '<div class="hero-caption">🍅 Tomato Market Analytics · Coimbatore District · '
        'Explore price movement, compare markets and study historical stability</div>',
        unsafe_allow_html=True,
    )
    st.markdown('</div>', unsafe_allow_html=True)

# -------------------- SIDEBAR FILTERS --------------------
st.sidebar.markdown("## 🌿 Market Controls")
st.sidebar.caption("Customize the dashboard using the filters below.")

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

all_markets = sorted(df["market_name"].unique().tolist())
selected_markets = st.sidebar.multiselect(
    "Markets",
    all_markets,
    default=all_markets,
)
if not selected_markets:
    st.warning("Select at least one market from the sidebar.")
    st.stop()

metric_choice = st.sidebar.selectbox(
    "Price metric",
    ["Modal price", "Minimum price", "Maximum price"],
)
metric_map = {
    "Modal price": "modal_price",
    "Minimum price": "min_price",
    "Maximum price": "max_price",
}
price_col = metric_map[metric_choice]
if price_col not in df.columns:
    st.sidebar.warning(f"{metric_choice} is not available. Modal price is used.")
    price_col = "modal_price"
    metric_choice = "Modal price"

filtered = df[
    df["date"].dt.date.between(date_start, date_end)
    & df["market_name"].isin(selected_markets)
].copy()
if filtered.empty:
    st.warning("No data matches the selected date and market filters.")
    st.stop()

st.sidebar.divider()
st.sidebar.caption(f"Dataset rows: {len(df):,}")
st.sidebar.caption(f"Available markets: {df['market_name'].nunique()}")
st.sidebar.caption(f"Coverage: {date_min:%d %b %Y} – {date_max:%d %b %Y}")
if TOMATO_IMAGE.exists():
    st.sidebar.image(str(TOMATO_IMAGE), use_container_width=True, caption="Tomato market analytics")

# -------------------- SUMMARY VALUES --------------------
avg_price = filtered[price_col].mean()
median_price = filtered[price_col].median()
max_price = filtered[price_col].max()
min_price = filtered[price_col].min()
market_count = filtered["market_name"].nunique()
record_count = len(filtered)
quantity_available = "quantity" in filtered.columns
avg_quantity = filtered["quantity"].mean() if quantity_available else np.nan

def kpi(label, value, note):
    st.markdown(
        f'<div class="kpi"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-note">{note}</div></div>',
        unsafe_allow_html=True,
    )

# -------------------- TABS --------------------
overview, trends, compare, risk, explorer = st.tabs([
    "▦ Overview", "⌁ Price Trends", "⇄ Market Comparison",
    "◈ Risk & Stability", "▤ Data Explorer"
])

# ============================================================
# OVERVIEW
# ============================================================
with overview:
    st.markdown('<div class="section-title">Market at a glance</div>', unsafe_allow_html=True)
    a, b, c, d, e = st.columns(5)
    with a: kpi("Average price", f"₹{avg_price:,.0f}", metric_choice)
    with b: kpi("Median price", f"₹{median_price:,.0f}", "Selected records")
    with c: kpi("Highest price", f"₹{max_price:,.0f}", "Selected period")
    with d: kpi("Markets", f"{market_count}", "Included in analysis")
    with e: kpi("Data records", f"{record_count:,}", "After filters")

    st.write("")
    left, right = st.columns([1.65, 1])
    with left:
        st.markdown('<div class="section-title">Price movement over time</div>', unsafe_allow_html=True)
        daily = filtered.groupby("date", as_index=False)[price_col].mean()
        fig = px.area(
            daily, x="date", y=price_col,
            color_discrete_sequence=["#6d9f45"],
            labels={"date": "Date", price_col: "Average price"},
        )
        fig.update_traces(line_width=2, fillcolor="rgba(139,184,83,.20)")
        fig.update_layout(
            height=340, margin=dict(l=10, r=10, t=20, b=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            hovermode="x unified",
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown('<div class="section-title">Market price leaderboard</div>', unsafe_allow_html=True)
        leaderboard = (
            filtered.groupby("market_name")[price_col].mean()
            .sort_values(ascending=False).head(8).reset_index()
        )
        fig = px.bar(
            leaderboard.sort_values(price_col),
            x=price_col, y="market_name", orientation="h",
            text_auto=".0f", color_discrete_sequence=["#477e4c"],
            labels={price_col: "Average price", "market_name": ""},
        )
        fig.update_layout(
            height=340, margin=dict(l=5, r=10, t=20, b=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-title">Monthly market pulse</div>', unsafe_allow_html=True)
    monthly = filtered.assign(month=filtered["date"].dt.to_period("M").astype(str))
    monthly = monthly.groupby("month", as_index=False).agg(
        average_price=(price_col, "mean"),
        records=(price_col, "size"),
    )
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=monthly["month"], y=monthly["records"], name="Records",
        marker_color="#b4cb75", opacity=.65, yaxis="y",
    ))
    fig.add_trace(go.Scatter(
        x=monthly["month"], y=monthly["average_price"], name="Average price",
        mode="lines+markers", line=dict(color="#174b35", width=3),
        yaxis="y2",
    ))
    fig.update_layout(
        height=320, margin=dict(l=10, r=10, t=25, b=10),
        yaxis=dict(title="Number of records"),
        yaxis2=dict(title="Average price", overlaying="y", side="right"),
        legend=dict(orientation="h", y=1.12),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig, use_container_width=True)

# ============================================================
# PRICE TRENDS
# ============================================================
with trends:
    st.markdown('<div class="section-title">Explore price behaviour</div>', unsafe_allow_html=True)
    x1, x2, x3 = st.columns(3)
    with x1:
        trend_market = st.selectbox("Market", sorted(filtered["market_name"].unique()), key="trend_market")
    with x2:
        frequency = st.selectbox("Time aggregation", ["Daily", "Weekly", "Monthly"], index=0)
    with x3:
        smooth_window = st.slider("Smoothing window", 1, 30, 7)

    trend_source = filtered[filtered["market_name"] == trend_market].copy()
    if frequency == "Weekly":
        trend_source["period"] = trend_source["date"].dt.to_period("W").dt.start_time
    elif frequency == "Monthly":
        trend_source["period"] = trend_source["date"].dt.to_period("M").dt.start_time
    else:
        trend_source["period"] = trend_source["date"].dt.floor("D")

    trend = trend_source.groupby("period", as_index=False)[price_col].mean()
    trend["moving_average"] = trend[price_col].rolling(smooth_window, min_periods=1).mean()

    show_average = st.checkbox("Show moving average", value=True)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=trend["period"], y=trend[price_col],
        mode="lines+markers", name=metric_choice,
        line=dict(color="#397c50", width=2),
    ))
    if show_average:
        fig.add_trace(go.Scatter(
            x=trend["period"], y=trend["moving_average"],
            mode="lines", name=f"Moving average ({smooth_window})",
            line=dict(color="#e1a52d", width=3, dash="dash"),
        ))
    fig.update_layout(
        height=440, hovermode="x unified",
        xaxis_title="Date", yaxis_title="Price (API reported)",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("**Compare two date periods**")
    st.caption("Choose a second period to compare the selected market's average price. The comparison uses the same market and price metric.")
    compare_dates = st.checkbox("Enable date-period comparison", value=False, key="enable_period_compare")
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
        if (isinstance(period_a_dates, (tuple, list)) and len(period_a_dates) == 2
                and isinstance(period_b_dates, (tuple, list)) and len(period_b_dates) == 2):
            a_start, a_end = period_a_dates
            b_start, b_end = period_b_dates
            period_a_df = df[
                (df["market_name"] == trend_market)
                & df["date"].dt.date.between(a_start, a_end)
            ]
            period_b_df = df[
                (df["market_name"] == trend_market)
                & df["date"].dt.date.between(b_start, b_end)
            ]
            if not period_a_df.empty and not period_b_df.empty:
                a_mean = period_a_df[price_col].mean()
                b_mean = period_b_df[price_col].mean()
                delta = a_mean - b_mean
                pct = (delta / b_mean * 100) if b_mean else np.nan
                p1, p2, p3 = st.columns(3)
                p1.metric("Period A average", f"₹{a_mean:,.2f}")
                p2.metric("Period B average", f"₹{b_mean:,.2f}")
                p3.metric("Difference (A − B)", f"₹{delta:,.2f}", f"{pct:+.1f}%" if pd.notna(pct) else None)
                period_summary = pd.DataFrame({
                    "Period": ["Period A", "Period B"],
                    "Average price": [a_mean, b_mean],
                    "Records": [len(period_a_df), len(period_b_df)],
                })
                fig = px.bar(
                    period_summary, x="Period", y="Average price",
                    color="Period", text_auto=".2f",
                    color_discrete_sequence=["#229954", "#e69a24"],
                )
                fig.update_layout(height=300, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("One of the selected periods has no records for this market.")
        else:
            st.info("Select a start and end date for both periods.")

    st.markdown("**Price distribution**")
    dist_type = st.radio("Distribution view", ["Box plot", "Violin plot", "Histogram"], horizontal=True)
    if dist_type == "Histogram":
        fig = px.histogram(trend_source, x=price_col, nbins=30, color_discrete_sequence=["#82a94e"])
    elif dist_type == "Violin plot":
        fig = px.violin(trend_source, y=price_col, box=True, points="outliers", color_discrete_sequence=["#82a94e"])
    else:
        fig = px.box(trend_source, y=price_col, points="outliers", color_discrete_sequence=["#82a94e"])
    fig.update_layout(height=320, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

# ============================================================
# MARKET COMPARISON
# ============================================================
with compare:
    st.markdown('<div class="section-title">Compare selected markets</div>', unsafe_allow_html=True)
    comparison_markets = st.multiselect(
        "Choose markets to compare",
        sorted(filtered["market_name"].unique()),
        default=sorted(filtered["market_name"].unique())[:min(4, market_count)],
        key="compare_markets",
    )
    if len(comparison_markets) < 2:
        st.info("Select at least two markets to compare.")
    else:
        comp = filtered[filtered["market_name"].isin(comparison_markets)].copy()
        comparison_metric = st.selectbox(
            "Comparison metric",
            ["Average price", "Median price", "Price standard deviation", "Average quantity"],
        )
        if comparison_metric == "Average price":
            summary = comp.groupby("market_name", as_index=False)[price_col].mean()
            value_col = price_col
        elif comparison_metric == "Median price":
            summary = comp.groupby("market_name", as_index=False)[price_col].median()
            value_col = price_col
        elif comparison_metric == "Price standard deviation":
            summary = comp.groupby("market_name", as_index=False)[price_col].std().fillna(0)
            value_col = price_col
        elif quantity_available:
            summary = comp.groupby("market_name", as_index=False)["quantity"].mean()
            value_col = "quantity"
        else:
            summary, value_col = pd.DataFrame(), None
            st.warning("Quantity is not available in this dataset.")

        if not summary.empty:
            fig = px.bar(
                summary.sort_values(value_col),
                x=value_col, y="market_name", orientation="h",
                color=value_col, text_auto=".2f",
                color_continuous_scale=["#dce8b8", "#2e6944"],
                labels={value_col: comparison_metric, "market_name": ""},
            )
            fig.update_layout(height=max(350, 55 * len(summary)), coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(summary.round(2), use_container_width=True, hide_index=True)

        st.markdown("**Multi-market price trend comparison**")
        trend_compare = (
            comp.groupby(["date", "market_name"], as_index=False)[price_col]
            .mean()
        )
        trend_fig = px.line(
            trend_compare, x="date", y=price_col, color="market_name",
            markers=False, labels={"date": "Date", price_col: "Average price", "market_name": "Market"},
        )
        trend_fig.update_layout(height=390, hovermode="x unified")
        st.plotly_chart(trend_fig, use_container_width=True)

        st.markdown("**Price vs quantity relationship**")
        if quantity_available:
            scatter = comp.dropna(subset=["quantity", price_col])
            fig = px.scatter(
                scatter, x="quantity", y=price_col, color="market_name",
                hover_data=["date"], opacity=.65,
                labels={"quantity": "Reported quantity", price_col: "Price"},
            )
            fig.update_layout(height=390)
            st.plotly_chart(fig, use_container_width=True)
            if len(scatter) > 2:
                corr = scatter[["quantity", price_col]].corr().iloc[0, 1]
                st.metric("Overall price–quantity correlation in selection", f"{corr:.3f}")
        else:
            st.info("Quantity column is not available, so the relationship chart cannot be displayed.")

# ============================================================
# RISK & STABILITY
# ============================================================
with risk:
    st.markdown('<div class="section-title">Historical price risk and stability</div>', unsafe_allow_html=True)
    st.caption("Volatility is calculated from the selected historical records; it is not a forecast.")
    risk_table = filtered.groupby("market_name").agg(
        Average_Price=(price_col, "mean"),
        Price_Std=(price_col, "std"),
        Minimum_Price=(price_col, "min"),
        Maximum_Price=(price_col, "max"),
        Observations=(price_col, "count"),
    ).reset_index()
    risk_table["Price_Std"] = risk_table["Price_Std"].fillna(0)
    risk_table["CV_Percentage"] = np.where(
        risk_table["Average_Price"] != 0,
        risk_table["Price_Std"] / risk_table["Average_Price"] * 100,
        np.nan,
    )
    risk_table = risk_table.sort_values("CV_Percentage", na_position="last")
    low_cv_market = risk_table.iloc[0]["market_name"]
    high_cv_market = risk_table.sort_values("CV_Percentage", ascending=False).iloc[0]["market_name"]

    r1, r2, r3 = st.columns(3)
    with r1: kpi("Lowest variability", low_cv_market, "Lowest CV in selected data")
    with r2: kpi("Highest variability", high_cv_market, "Highest CV in selected data")
    with r3: kpi("Markets assessed", str(len(risk_table)), "Historical comparison")

    fig = px.bar(
        risk_table.sort_values("CV_Percentage", ascending=True),
        x="CV_Percentage", y="market_name", orientation="h",
        color="CV_Percentage", text_auto=".1f",
        color_continuous_scale=["#b8d58a", "#e3a33b", "#a84235"],
        labels={"CV_Percentage": "Coefficient of variation (%)", "market_name": ""},
    )
    fig.update_layout(height=max(380, 38 * len(risk_table)), coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("**Risk-return style view**")
    fig = px.scatter(
        risk_table, x="CV_Percentage", y="Average_Price",
        size="Observations", color="Average_Price",
        hover_name="market_name", text="market_name",
        color_continuous_scale="YlGn",
        labels={"CV_Percentage": "Price variability (CV %)", "Average_Price": "Average price"},
    )
    fig.update_traces(textposition="top center")
    fig.update_layout(height=440, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("**Monthly price pattern heatmap**")
    heat = filtered.copy()
    heat["month_name"] = heat["date"].dt.month_name().str[:3]
    heat["year"] = heat["date"].dt.year.astype(str)
    month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    heat["month_name"] = pd.Categorical(heat["month_name"], categories=month_order, ordered=True)
    heat_data = heat.pivot_table(
        index="market_name", columns="month_name", values=price_col,
        aggfunc="mean", observed=False,
    )
    if not heat_data.empty:
        heat_fig = px.imshow(
            heat_data, aspect="auto", color_continuous_scale="YlGn",
            labels={"x": "Month", "y": "Market", "color": "Average price"},
        )
        heat_fig.update_layout(height=max(350, 32 * len(heat_data)))
        st.plotly_chart(heat_fig, use_container_width=True)

    st.markdown("**Market stability table**")
    st.dataframe(
        risk_table[[
            "market_name", "Average_Price", "Price_Std",
            "CV_Percentage", "Minimum_Price", "Maximum_Price", "Observations"
        ]].round(2),
        use_container_width=True,
        hide_index=True,
    )
    st.download_button(
        "Download risk analysis CSV",
        risk_table.to_csv(index=False).encode("utf-8"),
        "market_risk_analysis.csv",
        "text/csv",
    )

# ============================================================
# DATA EXPLORER
# ============================================================
with explorer:
    st.markdown('<div class="section-title">Explore and export the data</div>', unsafe_allow_html=True)
    search_text = st.text_input("Search market name", placeholder="Type a market name...")
    view = filtered.copy()
    if search_text:
        view = view[view["market_name"].str.contains(search_text, case=False, na=False)]

    available_columns = view.columns.tolist()
    default_columns = [c for c in [
        "date", "market_name", "market_id", "min_price",
        "max_price", "modal_price", "quantity"
    ] if c in available_columns]
    chosen_columns = st.multiselect(
        "Columns to display",
        available_columns,
        default=default_columns,
    )
    if not chosen_columns:
        st.info("Choose at least one column to display.")
    else:
        st.dataframe(
            view[chosen_columns].sort_values("date", ascending=False),
            use_container_width=True,
            height=440,
            hide_index=True,
        )

    st.download_button(
        "⬇ Download filtered records",
        view.to_csv(index=False).encode("utf-8"),
        "tomato_market_filtered_data.csv",
        "text/csv",
        use_container_width=True,
    )

    st.markdown("**Data quality snapshot**")
    q1, q2, q3 = st.columns(3)
    with q1: st.metric("Rows in current view", f"{len(view):,}")
    with q2: st.metric("Columns in current view", len(view.columns))
    with q3: st.metric("Missing cells", f"{int(view.isna().sum().sum()):,}")
    st.dataframe(
        pd.DataFrame({
            "Column": view.columns,
            "Missing values": [int(view[c].isna().sum()) for c in view.columns],
            "Data type": [str(view[c].dtype) for c in view.columns],
        }),
        use_container_width=True,
        hide_index=True,
    )

# -------------------- FOOTER --------------------
st.divider()
st.caption(
    "Agricultural Market Intelligence · Tomato · Coimbatore, Tamil Nadu"
)
st.warning(
    "Interpretation note: Prices and quantities are values reported in the source dataset. "
    "Confirm their units in the source documentation before operational or financial use. "
    "Historical price variability is not a guarantee of future performance or farmer profit. "
    "Reporting coverage may differ by market and date."
)
