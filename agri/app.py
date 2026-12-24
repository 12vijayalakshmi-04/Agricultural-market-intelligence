import base64
from pathlib import Path

import pandas as pd
import plotly.express as px
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(page_title="Tomato Market", page_icon="🍅", layout="wide")
BASE = Path(__file__).resolve().parent
NAMES = {1102: "Udumalpet", 10146: "RS Puram", 10147: "Singanallur", 10148: "Pollachi",
         10149: "Mettupalayam", 10150: "Kurichi", 10151: "Sulur", 10152: "Vadavalli",
         10153: "Sundarapuram", 10321: "Palladam", 10323: "Tiruppur North",
         10324: "Tiruppur South", 10325: "Dharapuram", 10326: "Kangayam"}


@st.cache_data
def load(path, changed):
    d = pd.read_csv(path)
    d["date"] = pd.to_datetime(d["date"], errors="coerce")
    d = d.dropna(subset=["date", "market_id", "modal_price"])
    d = d[d["modal_price"] > 0].drop_duplicates(["date", "market_id"])
    d["market"] = d["market_id"].astype(int).map(NAMES).fillna(d["market_id"].astype(str))
    d["kg"] = d["modal_price"] / 100  # ₹/quintal -> ₹/kg
    return d.sort_values("date")


CSV = BASE / "data" / "cleaned_tomato_data.csv"
df = load(CSV, CSV.stat().st_mtime)

last, first = df["date"].max(), df["date"].min()
ASSETS = BASE / "assets"


def pic(name):
    f = ASSETS / name
    return f"url(data:image/png;base64,{base64.b64encode(f.read_bytes()).decode()})" if f.exists() else "none"


st.markdown(f"""<style>
.stApp{{background:#f6faf2;color:#1f3327}} [data-testid="stSidebar"]{{background:#e8f3df}}
.block-container{{padding-top:3rem}}
h1,h3,h4{{color:#14432a!important}}
.hero{{background:{pic('tomato_farm.png')} right center/auto 100% no-repeat,#14532d;border-radius:16px;padding:38px 28px;margin:6px 0 14px}}
.hero h2,.hero p{{color:#fff!important;margin:0;text-shadow:0 2px 8px #000}}
.brand{{background:#14532d;border-radius:14px;padding:16px;font-size:1.4rem;font-weight:800}}
.brand,.brand small{{color:#fff}}
.card{{background:#fff;border:1px solid #dbe8d0;border-radius:14px;padding:14px;margin-bottom:10px;box-shadow:0 3px 10px #0000000f;transition:.2s}}
.card:hover{{transform:translateY(-4px);box-shadow:0 8px 18px #14532d33}}
.card span{{color:#52675a;font-size:.85rem}} .card b{{display:block;color:#14432a;font-size:1.45rem}}
.stTabs [data-baseweb="tab"]{{background:#e8f3df;border-radius:10px 10px 0 0;padding:8px 16px}}
.stTabs [aria-selected="true"]{{background:#14532d}} .stTabs [aria-selected="true"] p{{color:#fff!important}}
</style>""", unsafe_allow_html=True)

head, toggle = st.columns([4, 1])
lang = toggle.radio("Language", ["English", "தமிழ்"], index=1, horizontal=True, label_visibility="collapsed")


def t(ta, en):
    return ta if lang == "தமிழ்" else en


def cards(items):
    for col, (label, value) in zip(st.columns(len(items)), items):
        col.markdown(f'<div class="card"><span>{label}</span><b>{value}</b></div>', unsafe_allow_html=True)


def show(fig, title, height=340):
    fig.update_layout(title=title, height=height, template="plotly_white", margin=dict(l=10, r=10, t=50, b=10))
    st.plotly_chart(fig)


head.title("🍅 " + t("வேளாண் சந்தை ஆய்வு", "Agricultural Market Intelligence"))
head.caption(t("கோயம்புத்தூர் மற்றும் திருப்பூர் · தமிழ்நாடு", "Coimbatore & Tiruppur · Tamil Nadu"))
st.markdown(f'<div class="hero"><h2>{t("தக்காளி சந்தை வழிகாட்டி", "Tomato Market Guide")}</h2>'
            f'<p>{t("பார்க்க · ஒப்பிட · ஆராய", "Explore · Compare · Analyse")}</p></div>', unsafe_allow_html=True)
if (pd.Timestamp.today() - last).days > 3:
    st.warning(t(f"பழைய விலைகள்: {last:%d-%m-%Y} வரை மட்டும்.", f"Old prices, only up to {last:%d %b %Y}."))

side = st.sidebar
side.markdown(f'<div class="brand">🍅 Tomato Intelligence<br><small>{t("சந்தை ஆய்வு", "Market Analytics")}</small></div>',
              unsafe_allow_html=True)
span = side.date_input(t("📅 காலம்", "📅 Analysis period"), (first.date(), last.date()), first.date(), last.date(),
                       format="DD/MM/YYYY")
every = sorted(df["market"].unique())
picked = side.multiselect(t("📍 சந்தைகள் (காலி = எல்லாம்)", "📍 Markets (empty = all)"), every) or every
columns = {t("பொது விலை", "Modal price"): "modal_price", t("குறைந்த விலை", "Minimum price"): "min_price",
           t("அதிக விலை", "Maximum price"): "max_price"}
column = columns[side.selectbox(t("💰 விலை வகை", "💰 Price type"), list(columns))]
data = df[df["market"].isin(picked) & df["date"].between(pd.Timestamp(span[0]), pd.Timestamp(span[-1]))].copy()
if data.empty:
    st.warning(t("இந்தத் தேர்வில் தகவல் இல்லை.", "No data for this selection."))
    st.stop()
data["price"] = data[column]
side.markdown(f'<div class="card"><span>{t("தேர்ந்த பதிவுகள்", "Selected records")}</span><b>{len(data):,} / {len(df):,}</b></div>',
              unsafe_allow_html=True)
if (ASSETS / "basket.png").exists():
    side.image(str(ASSETS / "basket.png"))

mean = data.groupby("market")["price"].mean().sort_values()
cv = (data.groupby("market")["price"].std() / mean * 100).dropna().sort_values()
monthly = data.groupby(data["date"].dt.strftime("%Y-%m")).agg(price=("price", "mean"), records=("price", "size"))
cards([(t("₹ சராசரி / குவிண்டால்", "₹ Average / quintal"), f"₹{data['price'].mean():,.0f}"),
       (t("🏆 அதிகபட்ச விலை", "🏆 Highest price"), f"₹{data['price'].max():,.0f}"),
       (t("🏪 சந்தைகள்", "🏪 Markets"), data["market"].nunique()),
       (t("🗂 பதிவுகள்", "🗂 Records"), f"{len(data):,}"),
       (t("📅 மாதங்கள்", "📅 Months"), len(monthly))])

overview, farmer, trends, compare, risk, explorer = st.tabs([
    t("🏠 மேலோட்டம்", "🏠 Overview"), t("🌾 விவசாயி", "🌾 Farmer"), t("📈 விலை போக்கு", "📈 Price Trends"),
    t("⇄ ஒப்பீடு", "⇄ Comparison"), t("🛡 நிலைத்தன்மை", "🛡 Stability"), t("📋 தரவு", "📋 Data")])
daily = data.groupby("date", as_index=False)["price"].mean()

with overview:
    left, right = st.columns([1.6, 1])
    with left:
        weekly = daily.set_index("date")["price"].resample("W").mean().dropna()
        show(px.area(x=weekly.index, y=weekly.values, color_discrete_sequence=["#2e7d32"],
                     labels={"x": "", "y": "₹"}), t("விலை ஏற்ற இறக்கம் (வாரம்)", "Price movement (weekly)"))
    with right:
        show(px.bar(x=mean.tail(5).values, y=mean.tail(5).index, orientation="h", text_auto=",.0f",
                    color_discrete_sequence=["#43a047"], labels={"x": "₹", "y": ""}),
             t("🏆 அதிக சராசரி விலை சந்தைகள்", "🏆 Top markets by average price"))
    left, right = st.columns([1.6, 1])
    with left:
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_bar(x=monthly.index, y=monthly["records"], name=t("பதிவுகள்", "Records"), marker_color="#a5d6a7")
        fig.add_scatter(x=monthly.index, y=monthly["price"], name="₹", line_color="#14532d", secondary_y=True)
        show(fig, t("📅 மாத நிலவரம்", "📅 Monthly market pulse"))
    with right:
        st.subheader(t("💡 முக்கிய தகவல்கள்", "💡 Key insights"))
        st.success(t(f"அதிக சராசரி விலை: {mean.index[-1]}", f"Highest average price: {mean.index[-1]}"))
        if len(cv):
            st.success(t(f"விலை குறைவாக மாறியது: {cv.index[0]}", f"Least price variation: {cv.index[0]}"))
        st.success(t(f"அதிக விலை மாதம்: {monthly['price'].idxmax()}", f"Highest price month: {monthly['price'].idxmax()}"))
        st.caption(t("இவை கடந்த கால தகவல்; கணிப்பு அல்ல.", "Past data only, not a forecast."))

with farmer:
    latest = df[df["market"].isin(picked)].groupby("market").tail(1)
    recent = latest[latest["date"] >= last - pd.Timedelta(days=7)]
    if recent.empty:
        st.info(t("சமீபத்திய விலை இல்லை.", "No recent price."))
    else:
        kilos = st.slider(t("எத்தனை கிலோ?", "How many kg?"), 50, 5000, 500, 50)
        edit = st.data_editor(recent[["market", "kg"]].assign(transport=0), hide_index=True, disabled=["market", "kg"],
                              column_config={"market": t("சந்தை", "Market"), "kg": "₹ / kg",
                                             "transport": st.column_config.NumberColumn(t("✏️ வண்டி வாடகை ₹", "✏️ Transport ₹"), min_value=0)})
        edit["net"] = edit["kg"] * kilos - edit["transport"].fillna(0)
        cards([(f"{m} {r.market}", f"₹{r.net:,.0f}") for m, r in zip("🥇🥈🥉", edit.nlargest(3, "net").itertuples())])

with trends:
    step = st.radio(t("கால அளவு", "Group by"), ["D", "W", "MS"], horizontal=True,
                    format_func={"D": t("நாள்", "Daily"), "W": t("வாரம்", "Weekly"), "MS": t("மாதம்", "Monthly")}.get)
    series = daily.set_index("date")["price"].resample(step).mean().dropna()
    fig = px.line(x=series.index, y=series.values, markers=True, labels={"x": "", "y": "₹"})
    fig.update_xaxes(rangeslider_visible=True)
    show(fig, t("விலை போக்கு", "Price trend"), 420)

with compare:
    show(px.line(data, x="date", y="price", color="market", labels={"date": "", "price": "₹"}),
         t("சந்தை ஒப்பீடு (பெயரை அழுத்தி மறைக்கலாம்)", "Compare markets (tap a name to hide)"), 420)

with risk:
    show(px.bar(x=cv.values, y=cv.index, orientation="h", color=cv.values, color_continuous_scale="RdYlGn_r",
                labels={"x": "CV %", "y": ""}), t("குறைவு = விலை குறைவாக மாறியது", "Lower = steadier price"), 440)

with explorer:
    table = data[["date", "market", "modal_price", "min_price", "max_price", "quantity"]].sort_values("date", ascending=False)
    st.dataframe(table, hide_index=True)
    st.download_button(t("⬇ பதிவிறக்கு", "⬇ Download"), table.to_csv(index=False), "tomato.csv")
