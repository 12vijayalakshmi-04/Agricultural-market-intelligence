import base64
from pathlib import Path

import pandas as pd
import plotly.express as px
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

# ---------- Sidebar ----------
lang = st.radio("Language", ["தமிழ்", "English"], horizontal=True, label_visibility="collapsed")


def t(ta, en):
    return ta if lang == "தமிழ்" else en


picked = st.sidebar.multiselect(t("சந்தைகள் (காலி = எல்லாம்)", "Markets (empty = all)"),
                                sorted(df["market"].unique()))
months = sorted(df["date"].dt.strftime("%Y-%m").unique(), reverse=True)
period = st.sidebar.selectbox(t("காலம்", "Period"), ["all", "30", "90"] + months,
                              format_func=lambda p: {"all": t("முழு தரவு", "All data"),
                                                     "30": t("கடைசி 30 நாள்", "Last 30 days"),
                                                     "90": t("கடைசி 90 நாள்", "Last 90 days")}.get(p, p))
last = df["date"].max()
st.sidebar.info(t("கடைசி தகவல்: ", "Data up to: ") + f"{last:%d-%m-%Y}")

mine = df[df["market"].isin(picked)] if picked else df
if period in ("30", "90"):
    view = mine[mine["date"] > last - pd.Timedelta(days=int(period))]
elif period == "all":
    view = mine
else:
    view = mine[mine["date"].dt.strftime("%Y-%m") == period]

# ---------- Header ----------
image = BASE / "assets" / "tomato_farm.png"
back = "linear-gradient(120deg,#14532d,#b91c1c)"
if image.exists():
    pic = base64.b64encode(image.read_bytes()).decode()
    back = f"linear-gradient(rgba(10,40,20,.55),rgba(10,40,20,.55)),url(data:image/png;base64,{pic})"
st.markdown(f"""<style>
.stApp {{background:#f6f8f3;}}
.hero {{background:{back};background-size:cover;background-position:center;
border-radius:18px;padding:48px 28px;margin-bottom:18px;}}
.hero h1,.hero p {{color:#fff !important;margin:0;}}
[data-testid="stMetric"] {{background:#fff;border:1px solid #dbe5d3;border-left:6px solid #c0392b;
border-radius:14px;padding:14px;}}
</style><div class="hero"><h1>🍅 {t("தக்காளி சந்தை வழிகாட்டி", "Tomato Market Guide")}</h1>
<p>{t("கோயம்புத்தூர் மற்றும் திருப்பூர் சந்தைகள்", "Coimbatore and Tiruppur markets")}</p></div>""",
            unsafe_allow_html=True)

if (pd.Timestamp.today() - last).days > 3:
    st.warning(t(f"இவை {last:%d-%m-%Y} வரையிலான பழைய விலைகள். இன்றைய விலை அல்ல.",
                 f"Old prices, up to {last:%d %b %Y}. Not today's prices."))

farmer, analysis, records = st.tabs([t("🌾 விவசாயி", "🌾 Farmer"), t("📊 ஆய்வு", "📊 Analysis"),
                                     t("📋 தரவு", "📋 Data")])

with farmer:
    latest = mine.groupby("market").tail(1)
    recent = latest[latest["date"] >= last - pd.Timedelta(days=7)].sort_values("kg", ascending=False)
    if recent.empty:
        st.info(t("கடைசி 7 நாளில் இந்த சந்தைகளுக்கு விலை இல்லை.",
                  "No price for these markets in the last 7 days."))
    else:
        st.subheader(t("அதிக விலை சந்தைகள் (கடைசி பதிவு)", "Highest prices (last report)"))
        for col, medal, (_, r) in zip(st.columns(3), "🥇🥈🥉", recent.head(3).iterrows()):
            col.metric(f"{medal} {r['market']}", f"₹{r['kg']:.0f} / kg")
            col.caption(f"{r['date']:%d-%m-%Y}")
        st.subheader(t("🧮 உங்கள் கணக்கு", "🧮 Your calculation"))
        kilos = st.slider(t("எத்தனை கிலோ?", "How many kg?"), 50, 5000, 500, 50)
        edit = st.data_editor(
            recent[["market", "kg"]].assign(transport=0), hide_index=True,
            disabled=["market", "kg"], width="stretch",
            column_config={"market": t("சந்தை", "Market"), "kg": t("₹ / கிலோ", "₹ / kg"),
                           "transport": st.column_config.NumberColumn(
                               t("✏️ வண்டி வாடகை ₹", "✏️ Transport ₹"), min_value=0)})
        edit["net"] = edit["kg"] * kilos - edit["transport"].fillna(0)
        top = edit.loc[edit["net"].idxmax()]
        st.success(f"### {top['market']}: ₹{top['net']:,.0f}")
        fig = px.bar(edit.sort_values("net"), x="net", y="market", text_auto=",.0f",
                     color="net", color_continuous_scale=["#f4b183", "#2e7d32"],
                     labels={"net": t("கையில் ₹", "Amount left ₹"), "market": ""})
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig)

with analysis:
    if view.empty:
        st.info(t("இந்த தேர்வுக்கு தரவு இல்லை.", "No data for this selection."))
    else:
        # Fair ranking: compare each price with all markets' average on the same date.
        base = df.groupby("date")["kg"].agg(["mean", "count"])
        fair = view.join(base, on="date")
        fair = fair[fair["count"] >= 5]
        fair["diff"] = (fair["kg"] / fair["mean"] - 1) * 100
        rank = fair.groupby("market")["diff"].mean().sort_values()
        cv = view.groupby("market")["kg"].agg(lambda x: x.std() / x.mean() * 100).dropna()
        monthly = view.groupby(view["date"].dt.strftime("%Y-%m"))["kg"].mean()
        a, b, c = st.columns(3)
        if not rank.empty:
            a.metric(t("💰 அதே நாளில் அதிக விலை", "💰 Best on the same dates"),
                     rank.index[-1], f"{rank.iloc[-1]:+.1f}%")
        if not cv.empty:
            b.metric(t("⚖️ குறைவான மாற்றம்", "⚖️ Steadiest"), cv.idxmin())
        c.metric(t("📅 அதிக விலை மாதம்", "📅 Highest month"), monthly.idxmax(),
                 f"₹{monthly.max():.0f}/kg", delta_color="off")

        st.subheader(t("விலை போக்கு", "Price trend"))
        daily = view.groupby("date", as_index=False)["kg"].mean()
        fig = px.area(daily, x="date", y="kg", color_discrete_sequence=["#c0392b"],
                      labels={"date": "", "kg": "₹ / kg"})
        fig.update_xaxes(rangeslider_visible=True)
        st.plotly_chart(fig)

        if not rank.empty:
            st.subheader(t("சந்தை ஒப்பீடு: அதே நாள் சராசரியை விட %",
                           "Markets: % above or below the same-day average"))
            st.plotly_chart(px.bar(rank.reset_index(), x="diff", y="market", text_auto=".1f",
                                   color="diff", color_continuous_scale="RdYlGn",
                                   labels={"diff": "%", "market": ""}))

        st.subheader(t("எந்த கிழமையில் விலை அதிகம்?", "Which weekday pays more?"))
        week = view.groupby(view["date"].dt.dayofweek)["kg"].mean()
        names = t("திங்கள் செவ்வாய் புதன் வியாழன் வெள்ளி சனி ஞாயிறு",
                  "Mon Tue Wed Thu Fri Sat Sun").split()
        st.plotly_chart(px.bar(x=[names[i] for i in week.index], y=week.values,
                               labels={"x": "", "y": "₹ / kg"},
                               color_discrete_sequence=["#2e7d32"]))

        if "quantity" in view and view["quantity"].notna().any():
            st.subheader(t("வரத்து அதிகமானால் விலை குறையுமா?", "Do larger arrivals mean lower prices?"))
            st.plotly_chart(px.scatter(view, x="quantity", y="kg", color="market",
                                       labels={"quantity": t("வரத்து", "Quantity"), "kg": "₹ / kg"}))

with records:
    table = view[["date", "market", "kg", "quantity"]].sort_values("date", ascending=False)
    st.dataframe(table, hide_index=True, width="stretch")
    st.download_button(t("⬇ பதிவிறக்கு", "⬇ Download"), table.to_csv(index=False), "tomato.csv")
