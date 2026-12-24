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
.brand{{background:#14532d;border-radius:14px;padding:18px 12px;margin-bottom:28px;font-size:1.3rem;font-weight:800;text-align:center;line-height:1.5}}
.brand small{{display:block;font-size:.95rem;font-weight:600;margin-top:4px}}
.brand,.brand small{{color:#fff}}
.stApp{{background:linear-gradient(180deg,#eef7e4,#fbfdf8 320px)}}
.card{{display:flex;align-items:center;gap:12px;background:#fff;border:1px solid #e0ecd6;border-radius:14px;padding:14px;min-height:92px;margin-bottom:8px;box-shadow:0 4px 12px #14532d14;transition:.2s}}
.card:hover{{transform:translateY(-4px);box-shadow:0 10px 20px #14532d2b}}
.card i{{width:46px;height:46px;flex:none;border-radius:50%;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:1.3rem;color:#fff}}
.card span{{color:#3f5546;font-size:.82rem;font-weight:600}} .card b{{display:block;color:#10271a;font-size:1.3rem;line-height:1.25}}
[class*="st-key-panel"]{{background:#fff;border-color:#e0ecd6!important;border-radius:14px;box-shadow:0 4px 12px #14532d14}}
.title{{color:#14432a;font-weight:800;font-size:1.05rem}}
.stTabs [data-baseweb="tab-list"]{{gap:10px}}
.stTabs [data-baseweb="tab"]{{background:#e6f1dc;border-radius:10px;padding:8px 20px;font-weight:700}}
.stTabs [aria-selected="true"]{{background:#14532d}} .stTabs [aria-selected="true"] p{{color:#fff!important}}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{{display:none}}
</style>""", unsafe_allow_html=True)

head, toggle = st.columns([4, 1])
lang = toggle.radio("Language", ["English", "தமிழ்"], index=1, horizontal=True, label_visibility="collapsed")


def t(ta, en):
    return ta if lang == "தமிழ்" else en


def cards(items):
    for col, (icon, colour, label, value) in zip(st.columns(len(items)), items):
        col.markdown(f'<div class="card"><i style="background:{colour}">{icon}</i><div><span>{label}</span><b>{value}</b></div></div>',
                     unsafe_allow_html=True)


def panel(key, title, where=st):
    box = where.container(border=True, key=f"panel_{key}")
    box.markdown(f'<div class="title">{title}</div>', unsafe_allow_html=True)
    return box


def show(fig, key, title, where=st, height=300):
    fig.update_layout(height=height, template="plotly_white", margin=dict(l=10, r=10, t=10, b=10),
                      legend=dict(orientation="h", y=1.12), coloraxis_showscale=False)
    panel(key, title, where).plotly_chart(fig, key=f"chart_{key}", config={"displayModeBar": False})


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
info = panel("info", t("📊 தரவு விவரம்", "📊 Dataset information"), side)
info.markdown(f"""{t("மொத்தப் பதிவுகள்", "Original records")}: **{len(df):,}**  
{t("தேர்ந்தவை", "Filtered records")}: **{len(data):,}**  
{t("சந்தைகள்", "Markets")}: **{data["market"].nunique()}**  
📅 {first:%d %b %Y} – {last:%d %b %Y}""")
if (ASSETS / "basket.png").exists():
    side.image(str(ASSETS / "basket.png"))

mean = data.groupby("market")["price"].mean().sort_values()
cv = (data.groupby("market")["price"].std() / mean * 100).dropna().sort_values()
monthly = data.groupby(data["date"].dt.strftime("%Y-%m")).agg(price=("price", "mean"), records=("price", "size"))
cards([("₹", "#2e7d32", t("சராசரி / குவிண்டால்", "Average / quintal"), f"₹{data['price'].mean():,.0f}"),
       ("🏆", "#fb8c00", t("அதிகபட்ச விலை", "Highest price"), f"₹{data['price'].max():,.0f}"),
       ("🏪", "#7e57c2", t("சந்தைகள்", "Total markets"), data["market"].nunique()),
       ("🗂", "#00897b", t("பதிவுகள்", "Total records"), f"{len(data):,}"),
       ("📅", "#26a69a", t("தேர்ந்த காலம்", "Selected period"), f"{len(monthly)} {t('மாதம்', 'months')}")])

overview, farmer, trends, compare, risk, explorer = st.tabs([
    t("🏠 மேலோட்டம்", "🏠 Overview"), t("🌾 விவசாயி", "🌾 Farmer"), t("📈 விலை போக்கு", "📈 Price Trends"),
    t("⇄ ஒப்பீடு", "⇄ Comparison"), t("🛡 நிலைத்தன்மை", "🛡 Stability"), t("📋 தரவு", "📋 Data")])
daily = data.groupby("date", as_index=False)["price"].mean()

with overview:
    left, mid = st.columns([1.5, 1])
    weekly = daily.set_index("date")["price"].resample("W").mean().dropna()
    show(px.area(x=weekly.index, y=weekly.values, color_discrete_sequence=["#2e7d32"], labels={"x": "", "y": "₹"}),
         "move", t("📈 விலை ஏற்ற இறக்கம்", "📈 Price movement over time"), left)
    fig = px.bar(x=mean.tail(5).values, y=mean.tail(5).index, orientation="h", text_auto=",.0f",
                 color_discrete_sequence=["#43a047"], labels={"x": "", "y": ""})
    show(fig, "top", t("🏆 அதிக விலை சந்தைகள்", "🏆 Top markets by average price"), mid)
    left, mid = st.columns([1.5, 1])
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_bar(x=monthly.index, y=monthly["records"], name=t("பதிவுகள்", "Records"), marker_color="#9ccc65")
    fig.add_scatter(x=monthly.index, y=monthly["price"], name=t("சராசரி விலை", "Average price"),
                    mode="lines+markers", line_color="#14532d", secondary_y=True)
    show(fig, "pulse", t("📅 மாத நிலவரம்", "📅 Monthly market pulse"), left)
    box = panel("insight", t("💡 முக்கிய தகவல்கள்", "💡 Key insights"), mid)
    box.markdown(t(f"✅ அதிக சராசரி விலை: **{mean.index[-1]}**", f"✅ Highest average price: **{mean.index[-1]}**"))
    if len(cv):
        box.markdown(t(f"✅ விலை குறைவாக மாறியது: **{cv.index[0]}**", f"✅ Steadiest price: **{cv.index[0]}**"))
    best = monthly["price"].idxmax()
    box.markdown(t(f"✅ அதிக விலை மாதம்: **{best}**", f"✅ Highest price month: **{best}**"))
    box.caption(t("கடந்த கால தகவல்; கணிப்பு அல்ல.", "Past data only, not a forecast."))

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
        cards([(m, "#14532d", r.market, f"₹{r.net:,.0f}") for m, r in zip("🥇🥈🥉", edit.nlargest(3, "net").itertuples())])

with trends:
    step = st.radio(t("கால அளவு", "Group by"), ["D", "W", "MS"], horizontal=True,
                    format_func={"D": t("நாள்", "Daily"), "W": t("வாரம்", "Weekly"), "MS": t("மாதம்", "Monthly")}.get)
    series = daily.set_index("date")["price"].resample(step).mean().dropna()
    fig = px.line(x=series.index, y=series.values, markers=True, labels={"x": "", "y": "₹"},
                  color_discrete_sequence=["#2e7d32"])
    fig.update_xaxes(rangeslider_visible=True)
    show(fig, "trend", t("📈 விலை போக்கு", "📈 Price trend"), height=380)
    left, right = st.columns(2)
    week = data.groupby(data["date"].dt.dayofweek)["price"].mean()
    names = t("திங்கள் செவ்வாய் புதன் வியாழன் வெள்ளி சனி ஞாயிறு", "Mon Tue Wed Thu Fri Sat Sun").split()
    show(px.bar(x=[names[i] for i in week.index], y=week.values, labels={"x": "", "y": "₹"},
                color_discrete_sequence=["#66bb6a"]), "week", t("🗓 கிழமை வாரியாக", "🗓 Price by weekday"), left)
    show(px.histogram(data, x="price", nbins=30, color_discrete_sequence=["#fb8c00"], labels={"price": "₹"}),
         "hist", t("📊 விலை பரவல்", "📊 Price spread"), right)

with compare:
    show(px.line(data, x="date", y="price", color="market", labels={"date": "", "price": "₹", "market": ""}),
         "lines", t("⇄ சந்தை ஒப்பீடு", "⇄ Market comparison"), height=420)
    left, right = st.columns(2)
    show(px.bar(x=mean.values, y=mean.index, orientation="h", labels={"x": "₹", "y": ""},
                color_discrete_sequence=["#43a047"]), "avg", t("சராசரி விலை", "Average price"), left, 420)
    show(px.scatter(data, x="quantity", y="price", opacity=.5, color_discrete_sequence=["#7e57c2"],
                    labels={"quantity": t("வரத்து", "Quantity"), "price": "₹"}),
         "qty", t("வரத்தும் விலையும்", "Arrivals and price"), right, 420)

with risk:
    left, right = st.columns([1, 1.3])
    show(px.bar(x=cv.values, y=cv.index, orientation="h", color=cv.values, color_continuous_scale="RdYlGn_r",
                labels={"x": "CV %", "y": ""}), "cv", t("🛡 குறைவு = நிலையான விலை", "🛡 Lower = steadier"), left, 440)
    heat = data.assign(month=data["date"].dt.strftime("%Y-%m")).pivot_table(index="market", columns="month", values="price")
    show(px.imshow(heat, aspect="auto", color_continuous_scale="YlGn", labels={"x": "", "y": ""}),
         "heat", t("🌡 மாத வாரியாக விலை", "🌡 Monthly price pattern"), right, 440)

with explorer:
    table = data[["date", "market", "modal_price", "min_price", "max_price", "quantity"]].sort_values("date", ascending=False)
    box = panel("data", t("📋 பதிவுகள்", "📋 Records"))
    box.dataframe(table, hide_index=True, height=430)
    box.download_button(t("⬇ பதிவிறக்கு", "⬇ Download"), table.to_csv(index=False), "tomato.csv")
