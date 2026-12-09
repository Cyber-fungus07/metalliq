import html

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.constants import METALS, METAL_COLORS
from src.data_loader import load_price_trends, load_trade_flows
from src.data_processor import format_usd

st.set_page_config(
    page_title="Metalliq — Global Metals Trade",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .hero-header {
        border-left: 3px solid #D4AF37;
        padding: 0.25rem 0 0.25rem 1.15rem;
        margin-bottom: 1.5rem;
    }
    .hero-kicker {
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: #D4AF37;
        margin-bottom: 0.3rem;
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 600;
        color: #FAFAFA;
        margin: 0 0 0.3rem 0;
        line-height: 1.2;
    }
    .hero-subtitle {
        font-size: 0.95rem;
        color: #9BA4B5;
        margin: 0;
        max-width: 48rem;
    }
    div[data-testid="stMetric"] {
        background-color: #1A1D29;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-top: 2px solid #D4AF37;
        border-radius: 0;
        padding: 0.85rem 1rem;
    }
    .nav-card {
        background-color: #1A1D29;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 0;
        padding: 0.95rem 1rem;
        margin-bottom: 0.4rem;
        min-height: 98px;
    }
    .nav-card-title {
        font-size: 0.98rem;
        font-weight: 600;
        color: #FAFAFA;
        margin-bottom: 0.3rem;
    }
    .nav-card-desc {
        font-size: 0.85rem;
        color: #9BA4B5;
        line-height: 1.4;
        margin: 0;
    }
    a[data-testid="stPageLink-NavLink"] {
        border-radius: 0 !important;
    }
    .metals-line {
        font-size: 0.84rem;
        color: #9BA4B5;
        line-height: 1.7;
    }
    .metal-dot {
        width: 8px;
        height: 8px;
        display: inline-block;
        margin-right: 0.35rem;
        vertical-align: middle;
    }
    .metal-item {
        display: inline-block;
        margin-right: 1.1rem;
        color: #E6EAF2;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero-header">
        <div class="hero-kicker">Metalliq · Commodity Analytics</div>
        <h1 class="hero-title">Global Trade of Valuable Metals</h1>
        <p class="hero-subtitle">
            Bilateral trade flows, pricing history, and supply-chain corridors across precious, industrial, and battery metals.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

trades = load_trade_flows()
prices = load_price_trends()

if trades.empty:
    st.error("No data available. Run the data download scripts first.")
    st.stop()

# Halve the total so mirrored import/export legs aren't counted twice.
total_trade = trades["trade_value_usd"].sum() / 2
min_year = int(trades["year"].min())
max_year = int(trades["year"].max())

latest_year_total = trades.loc[trades["year"] == max_year, "trade_value_usd"].sum() / 2
prev_year_total = trades.loc[trades["year"] == max_year - 1, "trade_value_usd"].sum() / 2
yoy_delta = None
if prev_year_total > 0:
    yoy_pct = ((latest_year_total - prev_year_total) / prev_year_total) * 100
    yoy_delta = f"{yoy_pct:+.1f}% vs {max_year - 1}"

all_countries = len(set(trades["reporter"].dropna()) | set(trades["partner"].dropna()))

cards = st.columns(4)
cards[0].metric(f"Cumulative Trade ({min_year}–{max_year})", format_usd(total_trade))
cards[1].metric(f"{max_year} Volume", format_usd(latest_year_total), delta=yoy_delta)
cards[2].metric("Countries", all_countries, delta=f"{trades['reporter'].nunique()} reporters")
cards[3].metric("Metals", trades["metal"].nunique(), delta=f"{max_year - min_year + 1} years", delta_color="off")

st.divider()

left_col, right_col = st.columns([1.1, 1])

with left_col:
    st.subheader("Share by Metal")
    by_metal = trades.groupby("metal")["trade_value_usd"].sum().reset_index()
    by_metal["trade_value_usd"] = by_metal["trade_value_usd"] / 2
    by_metal = by_metal.sort_values("trade_value_usd", ascending=True)

    fig_metals = px.bar(
        by_metal,
        x="trade_value_usd",
        y="metal",
        orientation="h",
        color="metal",
        color_discrete_map=METAL_COLORS,
        template="plotly_dark",
    )
    fig_metals.update_traces(
        hovertemplate="<b>%{y}</b><br>Trade Value: $%{x:,.0f}<extra></extra>",
        showlegend=False,
    )
    fig_metals.update_layout(
        xaxis_title="Cumulative Trade Value (USD)",
        yaxis_title="",
        height=350,
        margin=dict(l=10, r=15, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig_metals, use_container_width=True)

with right_col:
    st.subheader("Annual Trade Volume")
    yearly_trade = trades.groupby("year")["trade_value_usd"].sum().reset_index()
    yearly_trade["trade_value_usd"] = yearly_trade["trade_value_usd"] / 2

    fig_trend = go.Figure(
        go.Scatter(
            x=yearly_trade["year"],
            y=yearly_trade["trade_value_usd"],
            mode="lines+markers",
            line=dict(color="#D4AF37", width=2.5),
            marker=dict(size=6, color="#FAFAFA", line=dict(width=1.5, color="#D4AF37")),
            fill="tozeroy",
            fillcolor="rgba(212, 175, 55, 0.1)",
            hovertemplate="<b>%{x}</b><br>Global Trade: $%{y:,.0f}<extra></extra>",
        )
    )
    fig_trend.update_layout(
        template="plotly_dark",
        xaxis_title="Year",
        yaxis_title="Annual Trade Value (USD)",
        height=350,
        margin=dict(l=10, r=15, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig_trend, use_container_width=True)

st.divider()
st.subheader("Modules")

MODULES = [
    (
        "pages/1_🌍_Global_Overview.py",
        "Global Overview",
        "Multi-year trade volume, export vs. import balance, and metal treemaps.",
        "Open Global Overview",
    ),
    (
        "pages/2_📈_Price_Trends.py",
        "Price Trends",
        "Historical prices, Base-100 index comparisons, correlations, and volume scatter.",
        "Open Price Trends",
    ),
    (
        "pages/3_🗺️_Trade_Maps.py",
        "Trade Maps",
        "World choropleth maps for exports, imports, and net trade balances.",
        "Open Trade Maps",
    ),
    (
        "pages/4_🔗_Trade_Networks.py",
        "Trade Networks",
        "Bilateral trade corridors via Sankey diagrams and force-directed network graphs.",
        "Open Trade Networks",
    ),
    (
        "pages/5_📊_Country_Deep_Dive.py",
        "Country Deep Dive",
        "National trade profiles, side-by-side comparisons, and top trading partners.",
        "Open Country Deep Dive",
    ),
]


def _render_nav_card(col, page_path: str, title: str, desc: str, label: str) -> None:
    with col:
        st.markdown(
            f'<div class="nav-card"><div class="nav-card-title">{html.escape(title)}</div>'
            f'<p class="nav-card-desc">{html.escape(desc)}</p></div>',
            unsafe_allow_html=True,
        )
        st.page_link(page_path, label=label, use_container_width=True)


top_row = st.columns(3)
for col, module in zip(top_row, MODULES[:3]):
    _render_nav_card(col, *module)

bottom_row = st.columns(3)
for col, module in zip(bottom_row[:2], MODULES[3:]):
    _render_nav_card(col, *module)

with bottom_row[2]:
    exports_by_country = (
        trades[trades["flow"] == "Export"].groupby("reporter")["trade_value_usd"].sum()
    )
    top_exporter = exports_by_country.idxmax() if not exports_by_country.empty else "N/A"
    latest_price_text = ""
    if not prices.empty:
        latest_p_year = int(prices["year"].max())
        gold_row = prices[(prices["year"] == latest_p_year) & (prices["metal"] == "Gold")]
        if not gold_row.empty:
            latest_price_text = f" · Gold ({latest_p_year}): ${gold_row['price_usd_per_kg'].iloc[0]:,.0f}/kg"
    st.markdown(
        '<div class="nav-card"><div class="nav-card-title">Highlights</div>'
        f'<p class="nav-card-desc">Top exporter: <b>{html.escape(str(top_exporter))}</b>'
        f'{html.escape(latest_price_text)}.<br>Select any module to inspect the underlying data.</p></div>',
        unsafe_allow_html=True,
    )

st.divider()

metals_html = "".join(
    f'<span class="metal-item">'
    f'<span class="metal-dot" style="background:{html.escape(spec["color"])};"></span>'
    f'{html.escape(metal)} <span style="color:#7C8596;">({", ".join(spec["hs_codes"])})</span>'
    f"</span>"
    for metal, spec in METALS.items()
)
st.markdown(f'<div class="metals-line">{metals_html}</div>', unsafe_allow_html=True)
st.caption("Sources: UN Comtrade · World Bank / IMF")
