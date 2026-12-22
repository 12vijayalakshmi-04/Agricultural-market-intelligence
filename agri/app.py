
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Agricultural Market Intelligence",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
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
    10326: "Kangayam Uzhavar Sandhai"
}


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data(file_path):
    df = pd.read_csv(file_path)

    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    # Handle common alternative column names
    aliases = {
        "modalprice": "modal_price",
        "modal_rate": "modal_price",
        "minprice": "min_price",
        "minimum_price": "min_price",
        "maxprice": "max_price",
        "maximum_price": "max_price",
        "market": "market_id",
        "marketid": "market_id",
        "quantity_arrivals": "quantity",
        "arrival_quantity": "quantity",
        "arrival": "quantity",
        "arrival_qty": "quantity",
        "reported_date": "date"
    }

    for old_name, new_name in aliases.items():
        if old_name in df.columns and new_name not in df.columns:
            df = df.rename(columns={old_name: new_name})

    required = ["date", "market_id", "modal_price"]

    missing = [col for col in required if col not in df.columns]

    if missing:
        raise ValueError(
            "Required columns missing: " + ", ".join(missing)
        )

    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    df["market_id"] = pd.to_numeric(
        df["market_id"], errors="coerce"
    )

    for col in ["modal_price", "min_price", "max_price", "quantity"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(
        subset=["date", "market_id", "modal_price"]
    ).copy()

    df["market_id"] = df["market_id"].astype(int)

    df["market_name"] = df["market_id"].map(MARKET_NAMES)

    df["market_name"] = df["market_name"].fillna(
        "Market " + df["market_id"].astype(str)
    )

    df = df.sort_values("date").reset_index(drop=True)

    return df


# --------------------------------------------------
# 3. CHECK FILE AND LOAD
# --------------------------------------------------

st.title("🌾 Agricultural Market Intelligence")
st.caption(
    "Tomato Market Analysis | Coimbatore District | Tamil Nadu"
)

if not DATA_DIR.exists():
    st.error(
        "Data folder not found. Create a folder named 'data' "
        "inside the 'agri' folder and upload the CSV file."
    )
    st.code(
        "agricultural-market-intelligence/\n"
        "├── agri/\n"
        "│   ├── app.py\n"
        "│   └── data/\n"
        "│       └── cleaned_tomato_data.csv\n"
        "└── requirements.txt"
    )
    st.stop()

if not DATA_FILE.exists():
    st.error(
        "cleaned_tomato_data.csv was not found inside agri/data."
    )
    st.info(
        "Please upload cleaned_tomato_data.csv into the data folder."
    )
    st.stop()

try:
    df = load_data(DATA_FILE)
except Exception as error:
    st.error("Unable to load the dataset.")
    st.exception(error)
    st.stop()

if df.empty:
    st.error("The dataset is empty. Please check the CSV file.")
    st.stop()


# --------------------------------------------------
# 4. SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.title("Dashboard Controls")

min_date = df["date"].min().date()
max_date = df["date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

market_options = sorted(df["market_name"].unique().tolist())

selected_markets = st.sidebar.multiselect(
    "Select Markets",
    options=market_options,
    default=market_options
)

if not selected_markets:
    st.warning("Please select at least one market.")
    st.stop()

filtered_df = df[
    (df["date"].dt.date >= start_date)
    & (df["date"].dt.date <= end_date)
    & (df["market_name"].isin(selected_markets))
].copy()

if filtered_df.empty:
    st.warning("No records available for the selected filters.")
    st.stop()

st.sidebar.divider()

st.sidebar.caption("Project Dataset")
st.sidebar.write("Commodity: Tomato")
st.sidebar.write("District: Coimbatore")
st.sidebar.write("Markets: 14")


# --------------------------------------------------
# 5. KPI CALCULATIONS
# --------------------------------------------------

total_records = len(filtered_df)
total_markets = filtered_df["market_name"].nunique()
average_price = filtered_df["modal_price"].mean()
highest_price = filtered_df["modal_price"].max()
lowest_price = filtered_df["modal_price"].min()

if "quantity" in filtered_df.columns:
    average_quantity = filtered_df["quantity"].mean()
else:
    average_quantity = None


# --------------------------------------------------
# 6. OVERVIEW
# --------------------------------------------------

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "Overview",
        "Price Explorer",
        "Market Comparison",
        "Risk Analysis",
        "Data Explorer"
    ]
)


with tab1:

    st.subheader("Market Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Records", f"{total_records:,}")
    c2.metric("Markets Analysed", total_markets)
    c3.metric("Average Modal Price", f"₹{average_price:,.2f}")
    c4.metric("Highest Modal Price", f"₹{highest_price:,.2f}")

    c5, c6, c7 = st.columns(3)

    c5.metric("Lowest Modal Price", f"₹{lowest_price:,.2f}")

    if average_quantity is not None:
        c6.metric("Average Reported Quantity", f"{average_quantity:,.2f}")
    else:
        c6.metric("Average Reported Quantity", "Not available")

    c7.metric(
        "Date Coverage",
        f"{filtered_df['date'].min():%d-%b-%Y} to "
        f"{filtered_df['date'].max():%d-%b-%Y}"
    )

    st.divider()

    st.subheader("Overall Price Trend")

    daily_price = (
        filtered_df.groupby("date", as_index=False)
        ["modal_price"].mean()
    )

    fig = px.line(
        daily_price,
        x="date",
        y="modal_price",
        markers=True,
        title="Average Daily Modal Price"
    )

    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Modal Price (API reported)",
        hovermode="x unified"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Market-wise Average Modal Price")

    market_summary = (
        filtered_df.groupby("market_name", as_index=False)
        ["modal_price"].mean()
        .sort_values("modal_price", ascending=False)
    )

    fig = px.bar(
        market_summary,
        x="market_name",
        y="modal_price",
        color="modal_price",
        title="Average Modal Price by Market",
        text_auto=".2f"
    )

    fig.update_layout(
        xaxis_title="Market",
        yaxis_title="Average Modal Price",
        xaxis_tickangle=-45
    )

    st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------
# 7. PRICE EXPLORER
# --------------------------------------------------

with tab2:

    st.subheader("Interactive Price Explorer")

    chart_market = st.selectbox(
        "Choose Market",
        sorted(filtered_df["market_name"].unique()),
        key="price_market"
    )

    chart_type = st.selectbox(
        "Choose Chart Type",
        ["Line Chart", "Area Chart", "Bar Chart"],
        key="price_chart_type"
    )

    trend_data = filtered_df[
        filtered_df["market_name"] == chart_market
    ].copy()

    trend_data = (
        trend_data.groupby("date", as_index=False)
        ["modal_price"].mean()
        .sort_values("date")
    )

    moving_average = st.slider(
        "Moving Average Window (Days)",
        min_value=1,
        max_value=30,
        value=7
    )

    trend_data["moving_average"] = (
        trend_data["modal_price"]
        .rolling(window=moving_average, min_periods=1)
        .mean()
    )

    if chart_type == "Line Chart":

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=trend_data["date"],
                y=trend_data["modal_price"],
                mode="lines",
                name="Modal Price"
            )
        )

        fig.add_trace(
            go.Scatter(
                x=trend_data["date"],
                y=trend_data["moving_average"],
                mode="lines",
                name=f"{moving_average}-Record Moving Average"
            )
        )

    elif chart_type == "Area Chart":

        fig = px.area(
            trend_data,
            x="date",
            y="modal_price",
            title="Modal Price Area Trend"
        )

    else:

        fig = px.bar(
            trend_data,
            x="date",
            y="modal_price",
            title="Daily Modal Price"
        )

    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Modal Price (API reported)",
        hovermode="x unified"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Price Statistics")

    st.dataframe(
        trend_data["modal_price"].describe().to_frame(
            name="Modal Price"
        ).round(2),
        use_container_width=True
    )


# --------------------------------------------------
# 8. MARKET COMPARISON
# --------------------------------------------------

with tab3:

    st.subheader("Compare Agricultural Markets")

    comparison_markets = st.multiselect(
        "Select Markets to Compare",
        options=sorted(filtered_df["market_name"].unique()),
        default=sorted(filtered_df["market_name"].unique())[:3],
        key="comparison_markets"
    )

    if len(comparison_markets) < 2:

        st.info("Select at least two markets for comparison.")

    else:

        comparison_df = filtered_df[
            filtered_df["market_name"].isin(comparison_markets)
        ]

        comparison_type = st.radio(
            "Comparison Metric",
            ["Average Modal Price", "Price Volatility", "Average Quantity"],
            horizontal=True
        )

        if comparison_type == "Average Modal Price":

            comparison = (
                comparison_df.groupby("market_name", as_index=False)
                ["modal_price"].mean()
            )

            y_column = "modal_price"

        elif comparison_type == "Price Volatility":

            comparison = (
                comparison_df.groupby("market_name")["modal_price"]
                .std()
                .reset_index(name="price_volatility")
            )

            y_column = "price_volatility"

        else:

            if "quantity" not in comparison_df.columns:

                st.warning("Quantity data is not available.")
                comparison = pd.DataFrame()
                y_column = None

            else:

                comparison = (
                    comparison_df.groupby("market_name", as_index=False)
                    ["quantity"].mean()
                )

                y_column = "quantity"

        if not comparison.empty and y_column:

            fig = px.bar(
                comparison,
                x="market_name",
                y=y_column,
                color=y_column,
                text_auto=".2f",
                title=comparison_type + " by Market"
            )

            fig.update_layout(
                xaxis_title="Market",
                yaxis_title=comparison_type,
                xaxis_tickangle=-45
            )

            st.plotly_chart(fig, use_container_width=True)

            st.dataframe(
                comparison.round(2),
                use_container_width=True
            )

    st.divider()

    st.subheader("Market Price Distribution")

    fig = px.box(
        filtered_df,
        x="market_name",
        y="modal_price",
        color="market_name",
        title="Price Distribution Across Markets"
    )

    fig.update_layout(
        xaxis_title="Market",
        yaxis_title="Modal Price",
        showlegend=False,
        xaxis_tickangle=-45
    )

    st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------
# 9. RISK ANALYSIS
# --------------------------------------------------

with tab4:

    st.subheader("Historical Price Risk Analysis")

    risk = (
        filtered_df.groupby("market_name")
        .agg(
            Average_Price=("modal_price", "mean"),
            Price_Std=("modal_price", "std"),
            Minimum_Price=("modal_price", "min"),
            Maximum_Price=("modal_price", "max"),
            Records=("modal_price", "count")
        )
        .reset_index()
    )

    risk["Price_Std"] = risk["Price_Std"].fillna(0)

    risk["CV_Percentage"] = (
        risk["Price_Std"] / risk["Average_Price"]
    ) * 100

    risk = risk.sort_values("CV_Percentage")

    st.markdown("**Coefficient of Variation (CV)**")

    st.write(
        "CV measures historical price variability relative to the "
        "average price. A lower CV indicates lower historical variability."
    )

    fig = px.bar(
        risk,
        x="market_name",
        y="CV_Percentage",
        color="CV_Percentage",
        text_auto=".2f",
        title="Market-wise Price Volatility"
    )

    fig.update_layout(
        xaxis_title="Market",
        yaxis_title="Coefficient of Variation (%)",
        xaxis_tickangle=-45
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Risk Ranking")

    risk["Risk_Rank"] = (
        risk["CV_Percentage"]
        .rank(method="dense")
        .astype(int)
    )

    st.dataframe(
        risk[
            [
                "Risk_Rank",
                "market_name",
                "Average_Price",
                "Price_Std",
                "CV_Percentage",
                "Records"
            ]
        ].round(2),
        use_container_width=True
    )

    st.caption(
        "Rank 1 represents the lowest historical price variability "
        "within the selected filters. This is not a guarantee of future prices."
    )


# --------------------------------------------------
# 10. DATA EXPLORER
# --------------------------------------------------

with tab5:

    st.subheader("Explore Market Dataset")

    st.write(
        "View the records based on the date and market filters "
        "selected in the sidebar."
    )

    search_market = st.text_input(
        "Search Market Name",
        placeholder="Enter market name..."
    )

    display_df = filtered_df.copy()

    if search_market:

        display_df = display_df[
            display_df["market_name"].str.contains(
                search_market,
                case=False,
                na=False
            )
        ]

    st.write(f"Records displayed: {len(display_df):,}")

    st.dataframe(
        display_df,
        use_container_width=True,
        height=450
    )

    csv_data = display_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Filtered Dataset (CSV)",
        data=csv_data,
        file_name="filtered_tomato_market_data.csv",
        mime="text/csv"
    )

    st.divider()

    st.subheader("Dataset Information")

    info1, info2, info3 = st.columns(3)

    info1.metric("Rows", len(display_df))
    info2.metric("Columns", len(display_df.columns))
    info3.metric(
        "Missing Values",
        int(display_df.isna().sum().sum())
    )

    st.download_button(
        label="Download Complete Dataset (CSV)",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="complete_tomato_market_data.csv",
        mime="text/csv"
    )


# --------------------------------------------------
# 11. FOOTER AND DATA DISCLAIMER
# --------------------------------------------------

st.divider()

st.caption(
    "Agricultural Market Intelligence | Tomato Market Analysis | "
    "Coimbatore, Tamil Nadu"
)

st.warning(
    "Data note: Values are reported by the source dataset. "
    "Price and quantity units should be verified from the source "
    "documentation before operational or financial decisions. "
    "Historical price stability does not guarantee future market "
    "performance or farmer profitability. Data coverage may vary "
    "across markets and dates."
)
