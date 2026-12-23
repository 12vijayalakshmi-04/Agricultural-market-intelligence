from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Agri Market Intelligence", page_icon="🍅", layout="wide")
BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "cleaned_tomato_data.csv"
IMAGE = BASE / "assets" / "tomato_farm.png"
NAMES = {1102: "Udumalpet", 10146: "RS Puram", 10147: "Singanallur"}
NAMES.update({i: f"{n} Uzhavar Sandhai" for i, n in {
    10148: "Pollachi", 10149: "Mettupalayam", 10150: "Kurichi", 10151: "Sulur",
    10152: "Vadavalli", 10153: "Sundarapuram", 10321: "Palladam", 10323: "Tiruppur North",
    10324: "Tiruppur South", 10325: "Dharapuram", 10326: "Kangayam"}.items()})
TIRUPPUR = [1102, 10321, 10323, 10324, 10325, 10326]


@st.cache_data
def load(path):
    d = pd.read_csv(path)
    d.columns = d.columns.str.strip().str.lower().str.replace(r"[ -]", "_", regex=True)
    aliases = {"modalprice": "modal_price", "modal_rate": "modal_price", "minprice": "min_price",
               "minimum_price": "min_price", "maxprice": "max_price", "maximum_price": "max_price",
               "market": "market_id", "marketid": "market_id", "arrival": "quantity",
               "arrival_qty": "quantity", "arrival_quantity": "quantity",
               "quantity_arrivals": "quantity", "reported_date": "date"}
    for old, new in aliases.items():
        if old in d.columns and new not in d.columns:
            d = d.rename(columns={old: new})
    d["date"] = pd.to_datetime(d["date"], errors="coerce")
    for c in ["market_id", "modal_price", "min_price", "max_price", "quantity"]:
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d.dropna(subset=["date", "market_id", "modal_price"]).drop_duplicates()
    d = d[d["modal_price"] > 0].copy()
    if {"min_price", "max_price"} <= set(d.columns):
        d = d[~(d["min_price"] > d["max_price"])].copy()
    d["market_id"] = d["market_id"].astype(int)
    d["market_name"] = d["market_id"].map(NAMES).fillna("Market " + d["market_id"].astype(str))
    d["district"] = np.where(d["market_id"].isin(TIRUPPUR), "Tiruppur",
                             np.where(d["market_id"].isin(NAMES), "Coimbatore", "Other"))
    return d.sort_values("date").reset_index(drop=True)


if not DATA.exists():
    st.error("data/cleaned_tomato_data.csv not found next to app.py")
    st.stop()
df = load(DATA)
if df.empty:
    st.error("The CSV has no usable records.")
    st.stop()
first, last = df["date"].min().date(), df["date"].max().date()

st.title("🍅 Agricultural Market Intelligence")
st.caption("Tomato markets in Coimbatore and Tiruppur districts")
if IMAGE.exists():
    st.image(str(IMAGE))

# ---------- Sidebar ----------
side = st.sidebar
lang = side.selectbox("Language / மொழி", ["தமிழ்", "English"])


def t(ta, en):
    return ta if lang == "தமிழ்" else en


side.header(t("வடிகட்டிகள்", "Filters"))
district = side.selectbox("District", ["All districts"] + sorted(df["district"].unique()))
pool = df if district == "All districts" else df[df["district"] == district]
markets = sorted(pool["market_name"].unique())
if side.selectbox("Markets", ["All markets", "Choose markets"]) == "Choose markets":
    markets = side.multiselect("Select markets", markets, default=markets[:1])

period = side.selectbox("Period", ["All data", "Last 30 days", "Last 3 months",
                                   "Last 1 year", "Choose month", "Custom dates"])
start, end = first, last
days = {"Last 30 days": 30, "Last 3 months": 91, "Last 1 year": 365}
if period in days:
    start = (df["date"].max() - pd.Timedelta(days=days[period] - 1)).date()
elif period == "Choose month":
    month = side.selectbox("Month", sorted(df["date"].dt.to_period("M").unique(), reverse=True),
                           format_func=lambda m: m.strftime("%b %Y"))
    start, end = month.start_time.date(), month.end_time.date()
elif period == "Custom dates":
    picked = side.date_input("Dates", (first, last), first, last)
    start, end = picked[0], picked[-1]

metrics = {"Modal price": "modal_price", "Minimum price": "min_price", "Maximum price": "max_price"}
label = side.selectbox("Price type", [k for k, v in metrics.items() if v in df.columns])
price = metrics[label]
data = pool[pool["market_name"].isin(markets) & pool["date"].dt.date.between(start, end)]

tabs = st.tabs(["🌾 Farmer Mode", "Overview", "Price Trends", "Comparison", "Risk", "Data"])

# ---------- Farmer Mode: newest data, ignores sidebar ----------
with tabs[0]:
    st.info(t("1) சந்தையை தேர்வு செய்யுங்கள் 2) கிலோ அளவு போடுங்கள் 3) வண்டி வாடகை நிரப்புங்கள்",
              "1) Pick a market 2) Enter your kilos 3) Fill in transport costs"))
    latest = df.groupby("market_name").tail(1).copy()
    age = (pd.Timestamp.today().normalize() - df["date"].max().normalize()).days
    if age > 3:
        st.error(t(f"⚠️ பழைய விலை. கடைசி தகவல் {last:%d-%m-%Y} ({age} நாட்களுக்கு முன்). இன்றைய விலையை சந்தையில் உறுதி செய்யுங்கள்.",
                   f"⚠️ Old prices. Last data {last:%d %b %Y} ({age} days ago). Confirm today's price at the market."))
    unit = st.selectbox(t("தரவில் விலை அலகு", "Price unit in the data"),
                        ["₹ / quintal (100 kg)", "₹ / kg"],
                        index=0 if df["modal_price"].median() > 200 else 1)
    latest["per_kg"] = latest["modal_price"] / (100 if "quintal" in unit else 1)
    name = st.selectbox(t("சந்தை", "Market"), sorted(latest["market_name"]))
    row = latest[latest["market_name"] == name].iloc[0]
    st.metric(t("கிலோ விலை (கடைசி பதிவு)", "Price per kg (last report)"), f"₹{row['per_kg']:,.2f}")
    st.caption(f"{row['date']:%d-%m-%Y}")

    st.subheader(t("விற்பனை கணக்கு", "Sales calculator"))
    kilos = st.number_input(t("தக்காளி (கிலோ)", "Tomatoes (kg)"), min_value=1, value=500)
    other = st.number_input(t("மற்ற செலவு (₹)", "Other costs (₹)"), min_value=0, value=0)
    st.write(t("ஒவ்வொரு சந்தைக்கும் வண்டி வாடகை நிரப்புங்கள்:", "Enter transport cost for each market:"))
    recent = latest[latest["date"] >= df["date"].max() - pd.Timedelta(days=7)]
    edit = st.data_editor(
        recent[["market_name", "date", "per_kg"]].assign(transport=0),
        disabled=["market_name", "date", "per_kg"], hide_index=True, key="transport",
        column_config={
            "market_name": t("சந்தை", "Market"),
            "date": st.column_config.DateColumn(t("தேதி", "Date"), format="DD-MM-YYYY"),
            "per_kg": t("₹ / கிலோ", "₹ / kg"),
            "transport": st.column_config.NumberColumn(t("வாடகை ₹", "Transport ₹"), min_value=0)})
    edit["net"] = edit["per_kg"] * kilos - edit["transport"].fillna(0) - other
    best = edit.sort_values("net", ascending=False)
    st.success(t("அதிக தொகை: ", "Highest amount: ")
               + f"{best.iloc[0]['market_name']}, ₹{best.iloc[0]['net']:,.0f}")
    st.dataframe(best[["market_name", "net"]].round(0).rename(columns={
        "market_name": t("சந்தை", "Market"), "net": t("கையில் நிற்கும் ₹", "Amount left ₹")}),
        hide_index=True)
    st.caption(t("வாடகை 0 என்றால் கணக்கில் சேராது. இது விலை கணிப்பு அல்ல.",
                 "Transport left at 0 is not counted. This is not a price forecast."))

if data.empty:
    for tab in tabs[1:]:
        tab.warning("No data for these filters.")
    st.stop()

stats = data.groupby("market_name")[price].agg(["mean", "median", "std", "min", "max", "count"])
stats["cv_%"] = stats["std"] / stats["mean"] * 100

with tabs[1]:
    st.info(t("தேர்ந்தெடுத்த காலத்தின் விலை சுருக்கம். வடிகட்டிகளை இடது பக்கம் மாற்றலாம்.", "Price summary for your selection. Change the filters on the left."))
    a, b, c, d = st.columns(4)
    a.metric("Average price", f"₹{data[price].mean():,.0f}")
    b.metric("Median price", f"₹{data[price].median():,.0f}")
    c.metric("Highest price", f"₹{data[price].max():,.0f}")
    d.metric("Records", f"{len(data):,}")
    top = stats["mean"].idxmax()
    st.success(t(f"இந்த காலத்தில் அதிக சராசரி விலை: {top} (₹{stats['mean'].max():,.0f})",
                 f"Highest average price in this period: {top} (₹{stats['mean'].max():,.0f})"))
    st.plotly_chart(px.area(data.groupby("date", as_index=False)[price].mean(),
                            x="date", y=price, title="Price over time"))
    st.plotly_chart(px.bar(stats["mean"].sort_values().reset_index(), x="mean",
                           y="market_name", title="Average price by market"))

with tabs[2]:
    st.info(t("ஒரு சந்தையின் விலை ஏற்ற இறக்கம். கோடு மேலே போனால் விலை உயர்வு.", "How one market's price moved. A rising line means a rising price."))
    one = st.selectbox("Market", sorted(data["market_name"].unique()), key="trend")
    freq = st.selectbox("Group by", ["Daily", "Weekly", "Monthly"])
    window = st.slider(f"Moving average ({freq.lower()} points)", 1, 30, 7)
    series = data[data["market_name"] == one].set_index("date")[price]
    series = series.resample({"Daily": "D", "Weekly": "W", "Monthly": "MS"}[freq]).mean().dropna()
    chart = pd.DataFrame({label: series, "Moving average": series.rolling(window, min_periods=1).mean()})
    st.plotly_chart(px.line(chart, markers=True))

    st.subheader("Compare two months")
    months = sorted(df["date"].dt.to_period("M").unique(), reverse=True)
    left, right = st.columns(2)
    m1 = left.selectbox("Month A", months, format_func=str)
    m2 = right.selectbox("Month B", months, index=min(1, len(months) - 1), format_func=str)
    own = df[df["market_name"] == one]
    v1, v2 = (own[own["date"].dt.to_period("M") == m][price].mean() for m in (m1, m2))
    if pd.notna(v1) and pd.notna(v2):
        left.metric("Month A average", f"₹{v1:,.0f}", f"{(v1 - v2) / v2 * 100:+.1f}% vs B")
        right.metric("Month B average", f"₹{v2:,.0f}")
    else:
        st.info("No records in one of these months.")
    kind = st.selectbox("Price spread chart", ["Box plot", "Violin plot", "Histogram"])
    spread = data[data["market_name"] == one]
    if kind == "Histogram":
        st.plotly_chart(px.histogram(spread, x=price))
    else:
        draw = px.box if kind == "Box plot" else px.violin
        st.plotly_chart(draw(spread, y=price))

with tabs[3]:
    st.info(t("சந்தைகளை ஒப்பிடுங்கள். சந்தை பெயரை அழுத்தினால் மறைக்கலாம்.", "Compare markets. Tap a name in the legend to hide it."))
    trend = data.groupby(["date", "market_name"], as_index=False)[price].mean()
    st.plotly_chart(px.line(trend, x="date", y=price, color="market_name"))
    st.dataframe(stats[["mean", "median", "std"]].round(2))
    if "quantity" in data.columns and data["quantity"].notna().any():
        st.plotly_chart(px.scatter(data, x="quantity", y=price, color="market_name",
                                   title="Price vs quantity"))

with tabs[4]:
    st.info(t("CV குறைவாக இருந்தால் கடந்த கால விலை அதிகம் மாறவில்லை.", "A lower CV means past prices changed less. It is not a forecast."))
    if stats["cv_%"].notna().any():
        calm = stats["cv_%"].idxmin()
        st.success(t(f"விலை மாற்றம் குறைவான சந்தை: {calm}", f"Market with the least price variation: {calm}"))
    st.plotly_chart(px.bar(stats["cv_%"].dropna().sort_values().reset_index(),
                           x="cv_%", y="market_name"))
    heat = data.assign(month=data["date"].dt.strftime("%Y-%m")).pivot_table(
        index="market_name", columns="month", values=price)
    st.plotly_chart(px.imshow(heat, aspect="auto", color_continuous_scale="YlGn"))
    st.dataframe(stats.round(2))
    st.download_button("Download risk CSV", stats.to_csv(), "market_risk.csv")

with tabs[5]:
    st.info(t("பதிவுகளை தேடி, பதிவிறக்கலாம்.", "Search the records and download them."))
    search = st.text_input("Search market")
    view = data[data["market_name"].str.contains(search, case=False, regex=False)]
    cols = st.multiselect("Columns", list(view.columns), default=list(view.columns))
    st.dataframe(view[cols], hide_index=True)
    st.download_button("Download filtered CSV", view.to_csv(index=False), "tomato_filtered.csv")
    st.write(f"Rows: {len(view):,}. Missing cells: {int(view.isna().sum().sum()):,}")

st.warning("Check price and quantity units in the source before any financial decision.")
