import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from db import ensure_database, fetch_readings, get_date_bounds, get_locations

st.set_page_config(
    page_title="Campus Pulse | CHRIST University",
    page_icon="🟣",
    layout="wide",
    initial_sidebar_state="expanded",
)

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
COLORS = {"Low": "#43d6a0", "Medium": "#f5bd62", "High": "#fa718c"}
HEAT_SCALE = [[0, "#0f2f3d"], [0.5, "#3f6fa6"], [1, "#c17de2"]]
ACCENT_SCALE = ["#43d6a0", "#54d8f5", "#9a8cff"]
LOCATION_PALETTE = ["#54d8f5", "#9a8cff", "#43d6a0", "#f5bd62", "#fa718c", "#7fb6ff", "#c17de2", "#8fd694"]

CSS = """
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;600;700;800&display=swap');
:root{--line:rgba(148,163,184,.14);--text:#eef4ff;--muted:#8fa3c0;--cyan:#54d8f5;--violet:#9a8cff;--green:#43d6a0}
html,body,[class*="css"]{font-family:'Manrope',sans-serif}
.stApp{background:radial-gradient(ellipse at 8% 0%,rgba(79,112,190,.18),transparent 36%),radial-gradient(ellipse at 92% 6%,rgba(139,94,198,.13),transparent 32%),#0d1523;color:var(--text);overflow-x:hidden}
.stApp::before{content:'';position:fixed;inset:-25%;background:radial-gradient(circle at 30% 30%,rgba(84,216,245,.07),transparent 38%),radial-gradient(circle at 72% 68%,rgba(154,140,255,.07),transparent 40%);animation:drift 24s ease-in-out infinite alternate;pointer-events:none;z-index:0}
[data-testid="stHeader"]{background:transparent}
.block-container{max-width:1320px;padding:2.2rem 2.2rem 3rem;position:relative;z-index:1}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#16233a,#0f1a2e);border-right:1px solid var(--line)}
[data-testid="stSidebar"] label,[data-testid="stSidebar"] p{color:#c9d6ea}
h1,h2,h3{color:var(--text)!important;letter-spacing:-.03em}
.eyebrow{font:500 .66rem 'DM Mono',monospace;letter-spacing:.16em;color:var(--cyan);text-transform:uppercase;animation:fadeIn .8s ease both}
.side-title{font-size:1.35rem;font-weight:800;margin:.25rem 0 .1rem;animation:rise .6s ease both}
.topbar{display:flex;justify-content:space-between;align-items:flex-end;flex-wrap:wrap;gap:14px;padding-bottom:18px;margin-bottom:20px;border-bottom:1px solid var(--line);animation:fadeDown .8s cubic-bezier(.2,.7,.2,1) both;position:relative}
.topbar::after{content:'';position:absolute;left:0;bottom:-1px;height:1px;width:100%;background:linear-gradient(90deg,transparent,var(--cyan),var(--violet),transparent);background-size:200% 100%;animation:flow 4s linear infinite}
.brand-title{font-size:2.5rem;font-weight:800;letter-spacing:-.045em;line-height:1.05;margin-top:4px;background:linear-gradient(90deg,#eef4ff,#54d8f5,#9a8cff,#eef4ff);background-size:250% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;animation:shimmer 7s linear infinite}
.chips{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.chip{background:rgba(25,39,61,.75);border:1px solid var(--line);border-radius:999px;padding:7px 13px;font-size:.76rem;color:#c4d0e3;transition:border-color .25s ease,transform .25s ease,box-shadow .25s ease;animation:rise .6s cubic-bezier(.2,.7,.2,1) both}
.chip:nth-child(2){animation-delay:.08s}
.chip:nth-child(3){animation-delay:.16s}
.chip:hover{border-color:rgba(84,216,245,.45);transform:translateY(-2px);box-shadow:0 8px 18px rgba(84,216,245,.1)}
.chip b{font:500 .6rem 'DM Mono',monospace;letter-spacing:.08em;color:var(--muted);margin-right:6px}
.status{display:inline-flex;align-items:center;gap:8px;border:1px solid rgba(76,224,160,.25);background:rgba(76,224,160,.07);border-radius:999px;padding:7px 13px;font:500 .62rem 'DM Mono',monospace;letter-spacing:.07em;color:#bcebd7;animation:rise .6s .24s cubic-bezier(.2,.7,.2,1) both}
.dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:#4ce0a0;box-shadow:0 0 0 0 rgba(76,224,160,.5);animation:pulse 1.8s infinite}
.status-line{display:flex;align-items:center;gap:8px;font-size:.85rem}
.page-intro{margin:.2rem 0 1.1rem;animation:rise .55s cubic-bezier(.2,.7,.2,1) both}
.page-intro h2{font-size:1.5rem;font-weight:800;margin:.25rem 0}
.page-intro h2::after{content:'';display:block;width:56px;height:3px;margin-top:9px;border-radius:9px;background:linear-gradient(90deg,var(--cyan),var(--violet));transform-origin:left;animation:grow .9s .25s cubic-bezier(.2,.7,.2,1) both}
.page-intro p{color:var(--muted);margin:0;max-width:720px;line-height:1.6}
.kpi{position:relative;overflow:hidden;background:linear-gradient(150deg,rgba(33,50,78,.92),rgba(20,33,55,.92));border:1px solid var(--line);border-radius:16px;padding:16px 18px 14px 20px;min-height:118px;display:flex;flex-direction:column;justify-content:center;transition:transform .3s cubic-bezier(.2,.7,.2,1),border-color .3s ease,box-shadow .3s ease;animation:rise .65s cubic-bezier(.2,.7,.2,1) both;animation-delay:calc(var(--i,0) * 110ms + 120ms)}
.kpi::before{content:'';position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--accent,var(--cyan));transition:width .3s ease}
.kpi::after{content:'';position:absolute;inset:0;background:linear-gradient(105deg,transparent 30%,rgba(255,255,255,.07) 50%,transparent 70%);transform:translateX(-120%);animation:sweep 1.4s ease both;animation-delay:calc(var(--i,0) * 110ms + 300ms);pointer-events:none}
.kpi:hover{transform:translateY(-4px);border-color:rgba(84,216,245,.4);box-shadow:0 16px 34px rgba(0,0,0,.22),0 0 0 1px rgba(84,216,245,.08)}
.kpi:hover::before{width:5px}
.kpi-label{color:#9eb0ca;font-size:.68rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase}
.kpi-value{color:#f4f8ff;font-size:1.7rem;font-weight:800;letter-spacing:-.04em;margin:.25rem 0;overflow-wrap:anywhere;line-height:1.2;animation:fadeIn .8s .3s both}
.kpi-foot{color:var(--muted);font-size:.7rem}
.section{margin:1.6rem 0 .7rem;animation:rise .55s cubic-bezier(.2,.7,.2,1) both}
.section-title{font-size:1.02rem;font-weight:800;padding-left:11px;border-left:3px solid var(--cyan);animation:slideIn .6s cubic-bezier(.2,.7,.2,1) both}
.section-note{color:var(--muted);font-size:.8rem;margin:.3rem 0 0 14px;line-height:1.5}
.insight{position:relative;overflow:hidden;background:linear-gradient(110deg,rgba(84,216,245,.08),rgba(154,140,255,.08));border:1px solid rgba(128,158,221,.2);border-radius:14px;padding:14px 18px;color:#dce8fa;font-size:.88rem;line-height:1.55;margin:.6rem 0;animation:rise .65s cubic-bezier(.2,.7,.2,1) both;transition:border-color .3s ease,transform .3s ease}
.insight::before{content:'';position:absolute;inset:0;background:linear-gradient(100deg,transparent 35%,rgba(255,255,255,.05) 50%,transparent 65%);transform:translateX(-100%);animation:sweep 2.4s .5s ease-in-out both;pointer-events:none}
.insight:hover{border-color:rgba(84,216,245,.45);transform:translateX(3px)}
.insight b{color:#f4f8ff}
.finding{position:relative;background:rgba(22,35,58,.7);border:1px solid var(--line);border-left:3px solid var(--violet);border-radius:12px;padding:12px 16px;margin:.5rem 0;color:#dce8fa;font-size:.88rem;line-height:1.5;animation:slideIn .6s cubic-bezier(.2,.7,.2,1) both;transition:transform .3s ease,background .3s ease,border-color .3s ease}
.finding:nth-of-type(1){animation-delay:.05s}
.finding:hover{transform:translateX(4px);background:rgba(28,44,70,.85);border-left-color:var(--cyan)}
.finding b{color:#f4f8ff}
.meter-row{display:grid;grid-template-columns:minmax(120px,190px) 1fr 64px;align-items:center;gap:14px;margin:.7rem 0;animation:rise .6s cubic-bezier(.2,.7,.2,1) both}
.meter-name{color:#dce8fa;font-size:.86rem;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.meter-track{height:10px;border-radius:999px;background:rgba(148,163,184,.12);overflow:hidden;position:relative}
.meter-fill{height:100%;border-radius:999px;background:linear-gradient(90deg,#43d6a0,#54d8f5,#9a8cff);background-size:200% 100%;transform-origin:left;animation:grow 1.2s cubic-bezier(.2,.7,.2,1) both,flow 3.5s linear infinite;box-shadow:0 0 14px rgba(84,216,245,.25)}
.meter-val{font:500 .72rem 'DM Mono',monospace;color:#bcd0ea;text-align:right}
[data-testid="stPlotlyChart"]{background:rgba(18,29,46,.45);border:1px solid rgba(148,163,184,.1);border-radius:16px;padding:6px 8px 2px;margin:.25rem 0 .75rem;overflow:hidden;animation:rise .75s cubic-bezier(.2,.7,.2,1) both;transition:border-color .35s ease,box-shadow .35s ease,transform .35s ease}
[data-testid="stPlotlyChart"]:hover{border-color:rgba(84,216,245,.3);box-shadow:0 14px 30px rgba(0,0,0,.18);transform:translateY(-2px)}
.stTabs [data-baseweb="tab-list"]{gap:8px;border-bottom:1px solid var(--line);padding-bottom:10px;margin-bottom:1rem;flex-wrap:wrap}
.stTabs [data-baseweb="tab"]{background:rgba(26,41,64,.7);border:1px solid rgba(148,163,184,.13);border-radius:11px;padding:9px 16px;transition:background .3s ease,transform .3s ease,border-color .3s ease,box-shadow .3s ease}
.stTabs [data-baseweb="tab"]:hover{transform:translateY(-2px);border-color:rgba(84,216,245,.35);box-shadow:0 6px 16px rgba(84,216,245,.1)}
.stTabs [aria-selected="true"]{background:linear-gradient(120deg,#24405a,#302e55)!important;border-color:rgba(84,216,245,.4)!important;box-shadow:0 6px 18px rgba(84,216,245,.14)}
.stTabs [data-baseweb="tab-panel"]{animation:rise .6s cubic-bezier(.2,.7,.2,1) both}
[data-testid="stDataFrame"]{animation:rise .7s cubic-bezier(.2,.7,.2,1) both}
[data-testid="stExpander"]{animation:rise .6s ease both;transition:border-color .3s ease}
[data-testid="stExpander"]:hover{border-color:rgba(84,216,245,.3)}
[data-testid="stSidebar"] [data-baseweb="select"] > div,[data-testid="stSidebar"] [data-testid="stDateInput"] > div{transition:border-color .25s ease,box-shadow .25s ease}
[data-testid="stSidebar"] [data-baseweb="select"] > div:hover,[data-testid="stSidebar"] [data-testid="stDateInput"] > div:hover{border-color:rgba(84,216,245,.45)!important;box-shadow:0 0 0 3px rgba(84,216,245,.08)}
.stDownloadButton button,.stButton button{transition:transform .25s ease,box-shadow .25s ease,background .25s ease}
.stDownloadButton button:hover,.stButton button:hover{transform:translateY(-2px);box-shadow:0 10px 22px rgba(84,216,245,.18)}
@keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}
@keyframes fadeIn{from{opacity:0}to{opacity:1}}
@keyframes fadeDown{from{opacity:0;transform:translateY(-10px)}to{opacity:1;transform:translateY(0)}}
@keyframes slideIn{from{opacity:0;transform:translateX(-10px)}to{opacity:1;transform:translateX(0)}}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes sweep{to{transform:translateX(120%)}}
@keyframes shimmer{to{background-position:-250% 0}}
@keyframes flow{from{background-position:0 0}to{background-position:200% 0}}
@keyframes drift{from{transform:translate3d(0,0,0) scale(1)}to{transform:translate3d(-3%,2%,0) scale(1.06)}}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(76,224,160,.5)}70%{box-shadow:0 0 0 7px rgba(76,224,160,0)}100%{box-shadow:0 0 0 0 rgba(76,224,160,0)}}
:focus-visible{outline:2px solid var(--cyan)!important;outline-offset:3px}
@media(max-width:900px){.block-container{padding:1.2rem}}
@media(max-width:700px){.brand-title{font-size:1.8rem}.kpi-value{font-size:1.4rem}.meter-row{grid-template-columns:110px 1fr 56px}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
"""
st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


@st.cache_resource
def bootstrap():
    return ensure_database()


@st.cache_data(show_spinner="Querying SQLite…")
def load_readings(start_iso, end_iso, locations):
    from datetime import date as _date
    return fetch_readings(_date.fromisoformat(start_iso), _date.fromisoformat(end_iso), list(locations))


def style_fig(fig, height=340, title=None, legend=False):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        title=dict(text=title, x=0, xanchor="left", y=0.97, yanchor="top",
                   font=dict(size=15, color="#f1f5ff")) if title else None,
        margin=dict(l=10, r=10, t=78 if title else 40, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Manrope, sans-serif", color="#c5d2e5", size=12),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="right", x=1,
                    bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
        hoverlabel=dict(bgcolor="#1a2a42", bordercolor="#526783", font=dict(color="#f8fbff", size=12)),
        transition=dict(duration=800, easing="cubic-in-out"),
        uirevision="campus-pulse",
    )
    fig.update_xaxes(showgrid=False, automargin=True, zeroline=False,
                     linecolor="rgba(148,163,184,.22)", tickfont=dict(color="#aebed4"))
    fig.update_yaxes(gridcolor="rgba(148,163,184,.12)", automargin=True, zeroline=False,
                     tickfont=dict(color="#aebed4"))
    return fig


def heatmap(pivot, height, title):
    fig = go.Figure(go.Heatmap(
        z=pivot.values, x=list(pivot.columns), y=list(pivot.index),
        colorscale=HEAT_SCALE, xgap=3, ygap=3,
        colorbar=dict(title="Occ. %", thickness=12),
        hovertemplate="%{y} · %{x}<br>Occupancy: %{z:.1f}%<extra></extra>",
    ))
    return style_fig(fig, height, title)


def page_intro(eyebrow, title, body):
    st.markdown(
        f'<div class="page-intro"><div class="eyebrow">{eyebrow}</div>'
        f'<h2>{title}</h2><p>{body}</p></div>',
        unsafe_allow_html=True,
    )


def kpi(index, label, value, foot, accent="#54d8f5"):
    st.markdown(
        f'<div class="kpi" style="--accent:{accent};--i:{index}"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div><div class="kpi-foot">{foot}</div></div>',
        unsafe_allow_html=True,
    )


def section(title, note=None):
    note_html = f'<div class="section-note">{note}</div>' if note else ""
    st.markdown(f'<div class="section"><div class="section-title">{title}</div>{note_html}</div>',
                unsafe_allow_html=True)


def insight(html):
    st.markdown(f'<div class="insight">{html}</div>', unsafe_allow_html=True)


def finding(html):
    st.markdown(f'<div class="finding">{html}</div>', unsafe_allow_html=True)


def show(fig):
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def pct(value):
    return "no data" if pd.isna(value) else f"{value:.1f}%"


def rating(value):
    if value < 40:
        return "Quiet"
    if value < 70:
        return "Moderate"
    return "Busy"


total_rows = bootstrap()
min_date, max_date = get_date_bounds()
all_locations = get_locations()

if "welcomed" not in st.session_state:
    st.toast(f"Loaded {total_rows:,} readings from SQLite", icon="🟣")
    st.session_state.welcomed = True

with st.sidebar:
    st.markdown('<div class="eyebrow">CHRIST University · MCA 411-2</div>'
                '<div class="side-title">🟣 Campus Pulse</div>', unsafe_allow_html=True)
    st.caption("Campus intelligence dashboard")
    st.divider()
    st.markdown("**Filters**")
    date_range = st.date_input("Observation period", value=(min_date, max_date),
                               min_value=min_date, max_value=max_date)
    locations = st.multiselect("Campus locations", all_locations, default=all_locations)
    st.divider()
    st.markdown('<div class="status-line"><span class="dot"></span> SQLite database connected</div>',
                unsafe_allow_html=True)
    st.caption(f"{total_rows:,} rows in `readings` · {len(all_locations)} illustrative locations")
    st.caption("Synthetic demonstration data, not live university telemetry.")

if isinstance(date_range, (tuple, list)):
    if len(date_range) == 2:
        start_date, end_date = date_range
    elif len(date_range) == 1:
        start_date = end_date = date_range[0]
    else:
        start_date, end_date = min_date, max_date
else:
    start_date = end_date = date_range

filtered = load_readings(start_date.isoformat(), end_date.isoformat(), tuple(sorted(locations)))

if filtered.empty:
    st.warning("No observations match these filters. Widen the date range or include more locations.")
    st.stop()

avg_occ = filtered["Occupancy_Rate"].mean()
high_share = filtered["Crowd_Level"].eq("High").mean() * 100
busiest = filtered.groupby("Location")["Occupancy_Rate"].mean().idxmax()
total_observations = len(filtered)
location_count = filtered["Location"].nunique()

st.markdown(
    '<div class="topbar"><div>'
    '<div class="eyebrow">Campus intelligence · MCA 411-2</div>'
    '<div class="brand-title">Campus Pulse</div></div>'
    '<div class="chips">'
    f'<span class="chip"><b>PERIOD</b>{start_date:%d %b} – {end_date:%d %b %Y}</span>'
    f'<span class="chip"><b>LOCATIONS</b>{location_count} selected</span>'
    f'<span class="chip"><b>READINGS</b>{total_observations:,}</span>'
    '<span class="status"><span class="dot"></span>SQLITE · DEMO DATA</span>'
    '</div></div>',
    unsafe_allow_html=True,
)

pages = st.tabs(["Overview", "Crowd intelligence", "Library", "Cafeteria", "Conclusions"])

with pages[0]:
    page_intro("Overview", "The pulse of campus",
               "A snapshot of activity across the selected spaces, with daily trends and the mix of crowd conditions.")
    c1, c2, c3, c4 = st.columns(4)
    with c1: kpi(0, "Average occupancy", f"{avg_occ:.1f}%", "Mean capacity utilization", "#54d8f5")
    with c2: kpi(1, "High-crowd readings", f"{high_share:.1f}%", "Share of selected readings", "#fa718c")
    with c3: kpi(2, "Busiest location", busiest, "Highest average utilization", "#9a8cff")
    with c4: kpi(3, "Locations included", f"{location_count}", "In the current filter", "#43d6a0")

    section("Activity over time", "Daily average occupancy. Hover to compare locations on the same day.")
    daily = filtered.groupby(["Date", "Location"], as_index=False)["Occupancy_Rate"].mean()
    fig = px.line(daily, x="Date", y="Occupancy_Rate", color="Location")
    fig.update_traces(line=dict(width=2.2), hovertemplate="%{fullData.name}: %{y:.1f}%<extra></extra>")
    fig.update_layout(hovermode="x unified", yaxis_title="Occupancy (%)", yaxis_range=[0, 100])
    show(style_fig(fig, 380, "Daily average occupancy", legend=True))

    left, right = st.columns(2)
    with left:
        loc = filtered.groupby("Location", as_index=False)["Occupancy_Rate"].mean().sort_values("Occupancy_Rate")
        fig2 = px.bar(loc, x="Occupancy_Rate", y="Location", orientation="h",
                      color="Occupancy_Rate", color_continuous_scale=ACCENT_SCALE)
        fig2.update_layout(coloraxis_showscale=False)
        fig2.update_traces(hovertemplate="%{y}<br>Average occupancy: %{x:.1f}%<extra></extra>")
        fig2.update_xaxes(title="Average occupancy (%)")
        show(style_fig(fig2, 340, "Average capacity utilization"))
    with right:
        mix = (filtered["Crowd_Level"].value_counts()
               .reindex(["Low", "Medium", "High"], fill_value=0)
               .rename_axis("Crowd level").reset_index(name="Readings"))
        fig3 = px.pie(mix, names="Crowd level", values="Readings", hole=0.66,
                      color="Crowd level", color_discrete_map=COLORS)
        fig3.update_traces(textinfo="percent", textfont=dict(size=12),
                           marker=dict(line=dict(color="#0d1523", width=2)),
                           pull=[0.02, 0.02, 0.02],
                           hovertemplate="%{label}: %{value:,} readings (%{percent})<extra></extra>")
        show(style_fig(fig3, 340, "Crowd condition mix", legend=True))

    busiest_value = filtered.loc[filtered["Location"] == busiest, "Occupancy_Rate"].mean()
    insight(f"<b>Key observation</b> · {busiest} records the highest average utilization in this selection "
            f"({busiest_value:.1f}% of its assumed capacity).")

with pages[1]:
    page_intro("Crowd intelligence", "Where and when people gather",
               "Compare crowd intensity by place and time slot, and replay how each space fills across the day.")
    c1, c2, c3 = st.columns(3)
    with c1: kpi(0, "Average occupancy", f"{avg_occ:.1f}%", "Across selected spaces", "#54d8f5")
    with c2: kpi(1, "High-crowd readings", f"{high_share:.1f}%", "Of selected readings", "#fa718c")
    with c3: kpi(2, "Busiest location", busiest, "Highest mean utilization", "#9a8cff")

    section("Campus replay", "Press play to step through each time slot and watch occupancy rise and fall.")
    replay = filtered.groupby(["Time_Slot", "Location"], as_index=False)["Occupancy_Rate"].mean()
    slot_order = sorted(replay["Time_Slot"].unique())
    replay_fig = px.bar(replay, x="Location", y="Occupancy_Rate", color="Location",
                        animation_frame="Time_Slot", range_y=[0, 100],
                        category_orders={"Time_Slot": slot_order},
                        color_discrete_sequence=LOCATION_PALETTE)
    replay_fig.update_traces(hovertemplate="%{x}<br>Occupancy: %{y:.1f}%<extra></extra>")
    replay_fig.update_yaxes(title="Occupancy (%)")
    replay_fig.update_xaxes(title="", tickangle=-20)
    show(style_fig(replay_fig, 420, "Occupancy by location through the day"))

    section("Crowd intensity map", "Average occupancy by location and time slot. Brighter cells mean fuller spaces.")
    heat_pivot = filtered.pivot_table(index="Location", columns="Time_Slot", values="Occupancy_Rate", aggfunc="mean")
    heat_pivot = heat_pivot.reindex(columns=sorted(heat_pivot.columns))
    show(heatmap(heat_pivot, 380, "Occupancy by location and time"))

    left, right = st.columns(2)
    with left:
        counts = filtered.groupby(["Location", "Crowd_Level"]).size().reset_index(name="Readings")
        fig2 = px.bar(counts, x="Location", y="Readings", color="Crowd_Level", barmode="stack",
                      color_discrete_map=COLORS)
        fig2.update_xaxes(tickangle=-20)
        fig2.update_traces(hovertemplate="%{x}<br>%{fullData.name}: %{y:,} readings<extra></extra>")
        show(style_fig(fig2, 360, "Crowd-level readings by location", legend=True))
    with right:
        fig3 = px.box(filtered, x="Location", y="Occupancy_Rate", color="Location", points="outliers",
                      color_discrete_sequence=LOCATION_PALETTE)
        fig3.update_layout(showlegend=False)
        fig3.update_xaxes(tickangle=-20)
        fig3.update_yaxes(title="Occupancy (%)", tickformat=".1f", hoverformat=".1f")
        fig3.update_traces(hovertemplate="%{x}<br>Occupancy: %{y:.1f}%<extra></extra>")
        show(style_fig(fig3, 360, "Occupancy spread"))

with pages[2]:
    page_intro("Library", "Study-space rhythm",
               "When the Central Library fills up, how many seats remain, and which periods are quieter.")
    library = filtered[filtered["Location"] == "Central Library"].copy()
    if library.empty:
        st.warning("Central Library is excluded by the current location filter. Add it in the sidebar to view library analytics.")
    else:
        peak_row = library.loc[library["Occupancy_Rate"].idxmax()]
        k1, k2, k3, k4 = st.columns(4)
        with k1: kpi(0, "Average occupancy", f"{library['Occupancy_Rate'].mean():.1f}%", "Of assumed library capacity", "#54d8f5")
        with k2: kpi(1, "Average seats free", f"{library['Available_Seats'].mean():.0f}", "Estimated seats per reading", "#43d6a0")
        with k3: kpi(2, "Peak occupancy", f"{library['Occupancy_Rate'].max():.1f}%", f"Highest reading · {peak_row['Time_Slot']}", "#fa718c")
        with k4: kpi(3, "Assumed capacity", f"{library['Capacity'].iloc[0]:,}", "Illustrative dataset value", "#9a8cff")

        by_time = library.groupby("Time_Slot", as_index=False)["Occupancy_Rate"].mean()
        peak_time = by_time.loc[by_time["Occupancy_Rate"].idxmax()]
        quiet_time = by_time.loc[by_time["Occupancy_Rate"].idxmin()]
        insight(f"<b>Busiest average slot</b> · {peak_time['Time_Slot']} at {peak_time['Occupancy_Rate']:.1f}% &nbsp;&nbsp;"
                f"<b>Quietest average slot</b> · {quiet_time['Time_Slot']} at {quiet_time['Occupancy_Rate']:.1f}%")

        left, right = st.columns(2)
        with left:
            fig = go.Figure(go.Scatter(
                x=by_time["Time_Slot"], y=by_time["Occupancy_Rate"], mode="lines+markers",
                line=dict(color="#54d8f5", width=3, shape="spline", smoothing=0.7),
                marker=dict(size=9, color="#9a8cff", line=dict(color="#0d1523", width=2)),
                fill="tozeroy", fillcolor="rgba(84,216,245,.12)",
                hovertemplate="%{x}<br>Average occupancy: %{y:.1f}%<extra></extra>"))
            fig.update_yaxes(range=[0, 100], title="Occupancy (%)")
            fig.update_xaxes(title="Time slot")
            show(style_fig(fig, 340, "Study-hour pattern"))
        with right:
            weekly = library.pivot_table(index="Day_Name", columns="Time_Slot", values="Occupancy_Rate", aggfunc="mean")
            weekly = weekly.reindex(index=[d for d in WEEKDAYS if d in weekly.index], columns=sorted(weekly.columns))
            show(heatmap(weekly, 340, "Weekly rhythm"))

        section("Seats and capacity", "Estimated free seats and daily utilization across the selected period.")
        daily_seats = library.groupby("Date", as_index=False).agg(
            Free_Seats=("Available_Seats", "mean"), Occupancy=("Occupancy_Rate", "mean"))
        left, right = st.columns(2)
        with left:
            fig_seats = px.area(daily_seats, x="Date", y="Free_Seats")
            fig_seats.update_traces(line_color="#54d8f5", fillcolor="rgba(84,216,245,.14)",
                                    hovertemplate="%{x|%b %d}<br>Estimated free seats: %{y:.0f}<extra></extra>")
            fig_seats.update_yaxes(title="Available seats")
            show(style_fig(fig_seats, 320, "Average available seats per day"))
        with right:
            fig_occ = px.line(daily_seats, x="Date", y="Occupancy", markers=True)
            fig_occ.update_traces(line_color="#9a8cff", line_width=3,
                                  hovertemplate="%{x|%b %d}<br>Occupancy: %{y:.1f}%<extra></extra>")
            fig_occ.update_yaxes(range=[0, 100], title="Occupancy (%)")
            show(style_fig(fig_occ, 320, "Daily capacity utilization"))

        with st.expander("Daily library readings and export"):
            detail = library.groupby(["Date", "Day_Name", "Time_Slot"], as_index=False).agg(
                Occupancy=("Occupancy_Rate", "mean"),
                Available_Seats=("Available_Seats", "mean"),
                Crowd_Level=("Crowd_Level", lambda s: s.mode().iloc[0]),
            ).rename(columns={"Day_Name": "Day", "Time_Slot": "Time",
                              "Occupancy": "Occupancy (%)", "Available_Seats": "Estimated free seats",
                              "Crowd_Level": "Typical crowd level"})
            detail["Date"] = detail["Date"].dt.date
            st.dataframe(detail.round({"Occupancy (%)": 1, "Estimated free seats": 1}),
                         use_container_width=True, hide_index=True)
            st.download_button("Download library summary (CSV)",
                               detail.to_csv(index=False).encode("utf-8"),
                               file_name="campus_pulse_library_summary.csv", mime="text/csv")

with pages[3]:
    page_intro("Cafeteria", "Find a calmer queue",
               "Estimated waiting times alongside occupancy, so you can see when the rush builds and when it clears.")
    cafe = filtered[filtered["Location"] == "Cafeteria"].copy()
    if cafe.empty:
        st.warning("Cafeteria is excluded by the current location filter. Add it in the sidebar to view cafeteria analytics.")
    else:
        c1, c2, c3 = st.columns(3)
        with c1: kpi(0, "Average wait", f"{cafe['Waiting_Time_Min'].mean():.1f} min", "Estimated queue duration", "#9a8cff")
        with c2: kpi(1, "Peak wait", f"{cafe['Waiting_Time_Min'].max():.0f} min", "Maximum estimated wait", "#fa718c")
        with c3: kpi(2, "Average occupancy", f"{cafe['Occupancy_Rate'].mean():.1f}%", "Of assumed cafeteria capacity", "#54d8f5")

        wait = cafe.groupby("Time_Slot", as_index=False).agg(
            Wait=("Waiting_Time_Min", "mean"), Occupancy=("Occupancy_Rate", "mean"))
        fig = go.Figure()
        fig.add_trace(go.Bar(x=wait["Time_Slot"], y=wait["Wait"], name="Average wait (min)",
                             marker=dict(color="#9a8cff", line=dict(width=0), cornerradius=6),
                             hovertemplate="%{x}<br>Average wait: %{y:.1f} min<extra></extra>"))
        fig.add_trace(go.Scatter(x=wait["Time_Slot"], y=wait["Occupancy"], name="Average occupancy (%)",
                                 mode="lines+markers", yaxis="y2",
                                 line=dict(color="#54d8f5", width=3, shape="spline", smoothing=0.7),
                                 marker=dict(size=8, line=dict(color="#0d1523", width=2)),
                                 hovertemplate="%{x}<br>Average occupancy: %{y:.1f}%<extra></extra>"))
        fig.update_layout(
            yaxis=dict(title="Wait (min)"),
            yaxis2=dict(title="Occupancy (%)", overlaying="y", side="right", showgrid=False, automargin=True))
        show(style_fig(fig, 360, "Queue pattern by time", legend=True))

        daily_wait = cafe.groupby("Date", as_index=False)["Waiting_Time_Min"].mean()
        fig2 = px.area(daily_wait, x="Date", y="Waiting_Time_Min")
        fig2.update_traces(line=dict(color="#ec83d2", width=2.5, shape="spline", smoothing=0.6),
                           fillcolor="rgba(236,131,210,.14)",
                           hovertemplate="%{x|%b %d}<br>Average wait: %{y:.1f} min<extra></extra>")
        fig2.update_yaxes(title="Minutes")
        show(style_fig(fig2, 300, "Average estimated wait by day"))

with pages[4]:
    page_intro("Conclusions", "What the period shows",
               "A plain summary of the recorded readings for the selected period. Every figure is an observed average, not a forecast.")

    loc_summary = filtered.groupby("Location", as_index=False).agg(
        Avg_Occupancy=("Occupancy_Rate", "mean"),
        Avg_Wait=("Waiting_Time_Min", "mean"),
        High_Share=("Crowd_Level", lambda s: s.eq("High").mean() * 100),
    ).sort_values("Avg_Occupancy", ascending=False)

    slot_avg = filtered.groupby("Time_Slot", as_index=False)["Occupancy_Rate"].mean().sort_values("Time_Slot")
    peak_slot = slot_avg.loc[slot_avg["Occupancy_Rate"].idxmax()]
    quiet_slot = slot_avg.loc[slot_avg["Occupancy_Rate"].idxmin()]

    top_loc = loc_summary.iloc[0]
    quiet_loc = loc_summary.iloc[-1]
    wait_loc = loc_summary.loc[loc_summary["Avg_Wait"].idxmax()]

    is_weekend = filtered["Day_Name"].isin(["Saturday", "Sunday"])
    weekday_avg = filtered.loc[~is_weekend, "Occupancy_Rate"].mean()
    weekend_avg = filtered.loc[is_weekend, "Occupancy_Rate"].mean()

    c1, c2, c3, c4 = st.columns(4)
    with c1: kpi(0, "Busiest space", top_loc["Location"], f"{top_loc['Avg_Occupancy']:.1f}% average occupancy", "#fa718c")
    with c2: kpi(1, "Quietest space", quiet_loc["Location"], f"{quiet_loc['Avg_Occupancy']:.1f}% average occupancy", "#43d6a0")
    with c3: kpi(2, "Peak time slot", peak_slot["Time_Slot"], f"{peak_slot['Occupancy_Rate']:.1f}% campus-wide average", "#9a8cff")
    with c4: kpi(3, "Longest average wait", f"{wait_loc['Avg_Wait']:.1f} min", wait_loc["Location"], "#54d8f5")

    section("Space pulse", "Average occupancy for each location across the selected period.")
    meters = "".join(
        f'<div class="meter-row" style="animation-delay:{i * 90}ms">'
        f'<div class="meter-name">{row.Location}</div>'
        f'<div class="meter-track"><div class="meter-fill" style="width:{row.Avg_Occupancy:.1f}%;'
        f'animation-delay:{i * 90}ms,{i * 90}ms"></div></div>'
        f'<div class="meter-val">{row.Avg_Occupancy:.1f}%</div></div>'
        for i, row in enumerate(loc_summary.itertuples())
    )
    st.markdown(f'<div>{meters}</div>', unsafe_allow_html=True)

    section("Key findings", "Each statement describes readings already in the dataset for the selected filters.")
    finding(f"<b>Most utilized space.</b> {top_loc['Location']} averages {top_loc['Avg_Occupancy']:.1f}% occupancy, "
            f"the highest of the selected locations.")
    finding(f"<b>Least utilized space.</b> {quiet_loc['Location']} averages {quiet_loc['Avg_Occupancy']:.1f}% occupancy "
            f"over the same period.")
    finding(f"<b>Campus-wide rhythm.</b> Across all selected spaces, occupancy is highest at {peak_slot['Time_Slot']} "
            f"and lowest at {quiet_slot['Time_Slot']}.")
    finding(f"<b>Waiting time.</b> {wait_loc['Location']} records the longest average estimated wait "
            f"at {wait_loc['Avg_Wait']:.1f} minutes.")
    finding(f"<b>Weekday versus weekend.</b> Weekday readings average {pct(weekday_avg)} occupancy, "
            f"compared with {pct(weekend_avg)} on weekends.")
    finding(f"<b>Crowd condition.</b> {high_share:.1f}% of all selected readings are classed as High crowd level.")

    left, right = st.columns([3, 2])
    with left:
        bar = px.bar(loc_summary.sort_values("Avg_Occupancy"), x="Avg_Occupancy", y="Location",
                     orientation="h", color="Avg_Occupancy", color_continuous_scale=ACCENT_SCALE)
        bar.update_layout(coloraxis_showscale=False)
        bar.update_traces(hovertemplate="%{y}<br>Average occupancy: %{x:.1f}%<extra></extra>")
        bar.update_xaxes(title="Average occupancy (%)", range=[0, 100])
        show(style_fig(bar, 380, "Average occupancy ranking"))
    with right:
        day_compare = pd.DataFrame({
            "Period": ["Weekdays", "Weekends"],
            "Occupancy": [weekday_avg, weekend_avg],
        }).dropna()
        if day_compare.empty:
            insight("Weekday and weekend comparison needs readings from both kinds of day.")
        else:
            comp = px.bar(day_compare, x="Period", y="Occupancy", color="Period",
                          color_discrete_map={"Weekdays": "#54d8f5", "Weekends": "#9a8cff"})
            comp.update_layout(showlegend=False)
            comp.update_traces(marker=dict(cornerradius=8),
                               hovertemplate="%{x}<br>Average occupancy: %{y:.1f}%<extra></extra>")
            comp.update_yaxes(title="Average occupancy (%)", range=[0, 100])
            show(style_fig(comp, 380, "Weekdays versus weekends"))

    section("Space summary", "Ratings use average occupancy: under 40% is Quiet, 40–70% is Moderate, and above 70% is Busy.")
    summary_table = loc_summary.assign(Rating=loc_summary["Avg_Occupancy"].map(rating)).rename(columns={
        "Location": "Campus location",
        "Avg_Occupancy": "Average occupancy (%)",
        "Avg_Wait": "Average wait (min)",
        "High_Share": "High-crowd readings (%)",
    })
    st.dataframe(summary_table.round(1), use_container_width=True, hide_index=True)

st.divider()
st.caption("CHRIST Campus Pulse · MCA Python Programming · MCA411-2. Independent academic prototype using "
           f"synthetic demonstration data. Not affiliated with or endorsed by CHRIST University. "
           f"{total_observations:,} readings in view.")