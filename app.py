import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import time
import html
import streamlit.components.v1 as components

# ─── Page Configuration ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="StockPulse — Live Market Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600;700&display=swap');

:root {
    --bg: #0a0e1a;
    --surface: #111827;
    --card: #1a2235;
    --border: #1e2d45;
    --accent: #00d4aa;
    --accent2: #4f8ef7;
    --red: #ff4d6d;
    --green: #00d4aa;
    --text: #e8edf5;
    --muted: #6b7a99;
    --gold: #f5c518;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: var(--bg) !important;
    color: var(--text) !important;
}

.stApp {
    background: var(--bg) !important;
    background-image: radial-gradient(ellipse at 20% 10%, rgba(0,212,170,0.06) 0%, transparent 50%),
                      radial-gradient(ellipse at 80% 80%, rgba(79,142,247,0.06) 0%, transparent 50%);
}

/* Header */
.pulse-header {
    text-align: center;
    padding: 2rem 0 1rem 0;
    margin-bottom: 1rem;
}
.pulse-logo {
    font-family: 'Space Mono', monospace;
    font-size: 3rem;
    font-weight: 700;
    background: linear-gradient(135deg, #00d4aa, #4f8ef7);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -2px;
    line-height: 1;
}
.pulse-sub {
    font-size: 0.9rem;
    color: var(--muted);
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-top: 0.3rem;
}

/* Metric Cards */
.metric-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.2rem 1.4rem;
    transition: all 0.2s ease;
    position: relative;
    overflow: hidden;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, #00d4aa, #4f8ef7);
}
.metric-label {
    font-size: 0.7rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 2px;
    margin-bottom: 0.4rem;
}
.metric-ticker {
    font-family: 'Space Mono', monospace;
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--text);
}
.metric-price {
    font-family: 'Space Mono', monospace;
    font-size: 1.5rem;
    font-weight: 700;
    margin: 0.2rem 0;
}
.metric-change-pos { color: #00d4aa; font-size: 0.85rem; font-weight: 600; }
.metric-change-neg { color: #ff4d6d; font-size: 0.85rem; font-weight: 600; }

/* Stock Table */
.stock-table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
.stock-table th {
    background: var(--surface);
    color: var(--muted);
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 2px;
    padding: 0.8rem 1rem;
    text-align: left;
    border-bottom: 1px solid var(--border);
}
.stock-table td {
    padding: 0.9rem 1rem;
    border-bottom: 1px solid var(--border);
    font-size: 0.9rem;
    vertical-align: middle;
}
.stock-table tr:hover td { background: rgba(255,255,255,0.02); }
.ticker-badge {
    font-family: 'Space Mono', monospace;
    font-weight: 700;
    font-size: 0.85rem;
    background: rgba(79,142,247,0.12);
    color: var(--accent2);
    padding: 0.2rem 0.6rem;
    border-radius: 6px;
    border: 1px solid rgba(79,142,247,0.25);
}
.pos-change { color: #00d4aa; font-weight: 600; font-family: 'Space Mono', monospace; }
.neg-change { color: #ff4d6d; font-weight: 600; font-family: 'Space Mono', monospace; }
.bar-pos { background: linear-gradient(90deg, #00d4aa, #00ffcc); height: 6px; border-radius: 3px; }
.bar-neg { background: linear-gradient(90deg, #ff4d6d, #ff8fa3); height: 6px; border-radius: 3px; }

/* Sidebar */
.sidebar-title {
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 2px;
    margin-bottom: 1rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid var(--border);
}

/* Override Streamlit defaults */
.stSelectbox > div > div {
    background: var(--card) !important;
    border-color: var(--border) !important;
    color: var(--text) !important;
}
.stTextInput > div > div > input {
    background: var(--card) !important;
    border-color: var(--border) !important;
    color: var(--text) !important;
    border-radius: 10px !important;
}
.stButton > button {
    background: linear-gradient(135deg, #00d4aa, #4f8ef7) !important;
    color: #0a0e1a !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 0.8rem !important;
    letter-spacing: 1px !important;
    padding: 0.5rem 1.5rem !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 20px rgba(0,212,170,0.3) !important;
}
[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}
.stMetric { background: var(--card); border-radius: 12px; padding: 0.8rem; }
div[data-testid="metric-container"] {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1rem;
}
div[data-testid="metric-container"] label { color: var(--muted) !important; }

/* Section headers */
.section-header {
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 3px;
    margin: 1.5rem 0 1rem 0;
    display: flex;
    align-items: center;
    gap: 0.8rem;
}
.section-header::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--border);
}

.status-dot {
    width: 8px; height: 8px;
    background: var(--green);
    border-radius: 50%;
    display: inline-block;
    animation: pulse-dot 2s infinite;
    margin-right: 6px;
}
@keyframes pulse-dot {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.3; }
}
</style>
""", unsafe_allow_html=True)

# ─── Stock Universe ────────────────────────────────────────────────────────────
ALL_STOCKS = {
    "🇺🇸 US Large Cap": [
        "AAPL","MSFT","GOOGL","AMZN","NVDA","META","TSLA","AVGO","ORCL","ADBE",
        "CRM","AMD","INTC","QCOM","TXN","NFLX","PYPL","INTU","AMAT","LRCX"
    ],
    "🏦 Finance": [
        "JPM","BAC","WFC","GS","MS","BRK-B","C","BLK","AXP","USB",
        "PNC","SCHW","CB","MMC","AON","TRV","MET","PRU","ALL","AFL"
    ],
    "🏥 Healthcare": [
        "JNJ","LLY","UNH","ABBV","MRK","TMO","ABT","DHR","BMY","AMGN",
        "GILD","ISRG","SYK","MDT","BSX","EW","DXCM","IDXX","A","IQV"
    ],
    "🛒 Consumer": [
        "WMT","PG","KO","PEP","COST","MCD","HD","NKE","SBUX","TGT",
        "LOW","YUM","CMG","DG","DLTR","EBAY","ETSY","W","RH","ROST"
    ],
    "⚡ Energy": [
        "XOM","CVX","COP","SLB","EOG","PXD","MPC","VLO","PSX","OXY",
        "HAL","DVN","FANG","APA","MRO","HES","BKR","NOV","FTI","CHK"
    ],
    "🏗️ Industrials": [
        "CAT","DE","HON","UPS","RTX","BA","GE","LMT","MMM","NOC",
        "GD","EMR","ETN","PH","ROK","CMI","IR","ITW","DOV","XYL"
    ],
    "🌐 Telecom & Media": [
        "T","VZ","TMUS","CMCSA","DIS","PARA","WBD","FOXA","NWSA","LUMN"
    ],
    "🏠 Real Estate": [
        "AMT","PLD","EQIX","CCI","PSA","WELL","DLR","SPG","O","EXR"
    ],
    "🌱 ETFs & Index": [
        "SPY","QQQ","DIA","IWM","VTI","VOO","VEA","EEM","GLD","SLV",
        "TLT","HYG","LQD","XLK","XLF","XLV","XLE","XLI","XLC","ARKK"
    ],
}

FLAT_STOCKS = [s for group in ALL_STOCKS.values() for s in group]

# ─── Data Fetching ─────────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def fetch_stock_data(tickers, period="1d"):
    try:
        data = yf.download(
            tickers, period=period, interval="1d",
            group_by="ticker", auto_adjust=True, progress=False, threads=True
        )
        return data
    except Exception as e:
        return None

@st.cache_data(ttl=300)
def get_stock_info(ticker):
    try:
        t = yf.Ticker(ticker)
        hist = t.history(period="5d")
        if hist.empty:
            return None
        current = float(hist["Close"].iloc[-1])
        prev = float(hist["Close"].iloc[-2]) if len(hist) > 1 else current
        change = current - prev
        pct = (change / prev) * 100 if prev else 0
        info = t.info
        return {
            "ticker": ticker,
            "price": current,
            "prev_close": prev,
            "change": change,
            "pct_change": pct,
            "name": info.get("shortName", ticker),
            "sector": info.get("sector", "—"),
            "market_cap": info.get("marketCap", 0),
            "volume": info.get("regularMarketVolume", 0),
            "pe_ratio": info.get("trailingPE", None),
            "52w_high": info.get("fiftyTwoWeekHigh", None),
            "52w_low": info.get("fiftyTwoWeekLow", None),
        }
    except:
        return None

@st.cache_data(ttl=300)
def get_chart_data(ticker, period):
    try:
        t = yf.Ticker(ticker)
        hist = t.history(period=period)
        return hist
    except:
        return pd.DataFrame()

def fmt_market_cap(val):
    if not val: return "—"
    if val >= 1e12: return f"${val/1e12:.2f}T"
    if val >= 1e9: return f"${val/1e9:.2f}B"
    if val >= 1e6: return f"${val/1e6:.2f}M"
    return f"${val:,.0f}"

def fmt_volume(val):
    if not val: return "—"
    if val >= 1e9: return f"{val/1e9:.2f}B"
    if val >= 1e6: return f"{val/1e6:.2f}M"
    if val >= 1e3: return f"{val/1e3:.2f}K"
    return str(val)

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-title">📡 StockPulse Controls</div>', unsafe_allow_html=True)

    # Search
    st.markdown("**🔍 Search Stocks**")
    search_query = st.text_input("", placeholder="e.g. AAPL, TSLA, NVDA...", label_visibility="collapsed")

    st.markdown("---")

    # Sector filter
    st.markdown("**📂 Sector**")
    sector_options = ["All Sectors"] + list(ALL_STOCKS.keys())
    selected_sector = st.selectbox("", sector_options, label_visibility="collapsed")

    st.markdown("---")

    # Sort
    st.markdown("**↕️ Sort By**")
    sort_by = st.selectbox("", ["% Change (High→Low)", "% Change (Low→High)", "Price (High→Low)", "Price (Low→High)", "Alphabetical"], label_visibility="collapsed")

    st.markdown("---")

    # Watchlist
    st.markdown("**⭐ Watchlist**")
    watchlist = st.multiselect("Add to watchlist:", FLAT_STOCKS, default=["AAPL","MSFT","NVDA","TSLA","GOOGL"], label_visibility="collapsed")

    st.markdown("---")

    # Chart period
    st.markdown("**📅 Chart Period**")
    chart_period = st.radio("", ["1mo","3mo","6mo","1y","2y","5y"], index=3, horizontal=True, label_visibility="collapsed")

    st.markdown("---")
    st.markdown(f'<span class="status-dot"></span><span style="font-size:0.75rem;color:#6b7a99;">Live · Updates every 5min</span>', unsafe_allow_html=True)
    st.markdown(f'<p style="font-size:0.7rem;color:#3d4f6e;margin-top:0.5rem;">Last refresh: {datetime.now().strftime("%H:%M:%S")}</p>', unsafe_allow_html=True)

# ─── Header ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="pulse-header">
    <div class="pulse-logo">📈 StockPulse</div>
    <div class="pulse-sub">Live Global Market Intelligence</div>
</div>
""", unsafe_allow_html=True)

# ─── Determine Stocks to Show ─────────────────────────────────────────────────
if search_query.strip():
    query = search_query.upper().strip()
    display_tickers = [s for s in FLAT_STOCKS if query in s] or [query]
elif selected_sector != "All Sectors":
    display_tickers = ALL_STOCKS[selected_sector]
else:
    display_tickers = FLAT_STOCKS

# ─── Watchlist Cards ──────────────────────────────────────────────────────────
if watchlist:
    st.markdown('<div class="section-header">⭐ Watchlist</div>', unsafe_allow_html=True)
    cols = st.columns(min(len(watchlist), 5))
    for i, ticker in enumerate(watchlist[:5]):
        with cols[i]:
            with st.spinner(""):
                info = get_stock_info(ticker)
            if info:
                chg_cls = "metric-change-pos" if info["pct_change"] >= 0 else "metric-change-neg"
                sign = "▲" if info["pct_change"] >= 0 else "▼"
                color = "#00d4aa" if info["pct_change"] >= 0 else "#ff4d6d"
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">{info['name'][:20]}</div>
                    <div class="metric-ticker">{ticker}</div>
                    <div class="metric-price" style="color:{color}">${info['price']:.2f}</div>
                    <div class="{chg_cls}">{sign} {abs(info['pct_change']):.2f}% &nbsp; {sign} ${abs(info['change']):.2f}</div>
                </div>
                """, unsafe_allow_html=True)

# ─── Market Overview (Top Movers) ─────────────────────────────────────────────
st.markdown('<div class="section-header">🔥 Top Movers Today</div>', unsafe_allow_html=True)

sample_tickers = ["NVDA","TSLA","META","AAPL","AMZN","MSFT","GOOGL","AMD","NFLX","AVGO"]
with st.spinner("Fetching market data..."):
    mover_data = []
    for t in sample_tickers:
        info = get_stock_info(t)
        if info:
            mover_data.append(info)

if mover_data:
    mover_df = pd.DataFrame(mover_data).sort_values("pct_change", ascending=False)
    gainers = mover_df[mover_df["pct_change"] >= 0].head(3)
    losers = mover_df[mover_df["pct_change"] < 0].tail(3)

    gc, lc = st.columns(2)
    with gc:
        st.markdown("**🟢 Top Gainers**")
        for _, row in gainers.iterrows():
            st.markdown(f"""
            <div class="metric-card" style="margin-bottom:0.5rem;border-color:#1a3d2e;">
                <span class="ticker-badge">{row['ticker']}</span>
                <span style="color:#6b7a99;font-size:0.8rem;margin-left:0.5rem;">{row['name'][:25]}</span>
                <span style="float:right;font-family:'Space Mono',monospace;color:#00d4aa;font-weight:700;">▲ {row['pct_change']:.2f}%</span>
                <div style="clear:both;margin-top:0.3rem;font-family:'Space Mono',monospace;font-size:1.1rem;">${row['price']:.2f}</div>
            </div>
            """, unsafe_allow_html=True)
    with lc:
        st.markdown("**🔴 Top Losers**")
        for _, row in losers.iterrows():
            st.markdown(f"""
            <div class="metric-card" style="margin-bottom:0.5rem;border-color:#3d1a1a;">
                <span class="ticker-badge" style="color:#ff4d6d;border-color:rgba(255,77,109,0.25);background:rgba(255,77,109,0.1);">{row['ticker']}</span>
                <span style="color:#6b7a99;font-size:0.8rem;margin-left:0.5rem;">{row['name'][:25]}</span>
                <span style="float:right;font-family:'Space Mono',monospace;color:#ff4d6d;font-weight:700;">▼ {abs(row['pct_change']):.2f}%</span>
                <div style="clear:both;margin-top:0.3rem;font-family:'Space Mono',monospace;font-size:1.1rem;">${row['price']:.2f}</div>
            </div>
            """, unsafe_allow_html=True)

# ─── Main Stock Table ──────────────────────────────────────────────────────────
st.markdown(f'<div class="section-header">📊 All Stocks — {selected_sector if selected_sector != "All Sectors" else "Full Market"} ({len(display_tickers)} stocks)</div>', unsafe_allow_html=True)

# Limit for performance
MAX_DISPLAY = 60
show_tickers = display_tickers[:MAX_DISPLAY]

if len(display_tickers) > MAX_DISPLAY:
    st.info(f"Showing first {MAX_DISPLAY} of {len(display_tickers)} stocks. Use Search or Sector filter to narrow down.")

with st.spinner(f"Loading {len(show_tickers)} stocks..."):
    stock_rows = []
    progress = st.progress(0)
    for i, ticker in enumerate(show_tickers):
        info = get_stock_info(ticker)
        if info:
            stock_rows.append(info)
        progress.progress((i + 1) / len(show_tickers))
    progress.empty()

if stock_rows:
    df = pd.DataFrame(stock_rows)

    # Sort
    if sort_by == "% Change (High→Low)":
        df = df.sort_values("pct_change", ascending=False)
    elif sort_by == "% Change (Low→High)":
        df = df.sort_values("pct_change", ascending=True)
    elif sort_by == "Price (High→Low)":
        df = df.sort_values("price", ascending=False)
    elif sort_by == "Price (Low→High)":
        df = df.sort_values("price", ascending=True)
    else:
        df = df.sort_values("ticker")

    max_abs_pct = df["pct_change"].abs().max() or 1

    # Render table
    table_html = """
    <div style="overflow-x:auto;background:#111827;border-radius:16px;border:1px solid #1e2d45;padding:0.5rem;">
    <table class="stock-table" style="width:100%;border-collapse:collapse;">
    <thead>
    <tr>
        <th>#</th>
        <th>Ticker</th>
        <th>Company</th>
        <th>Price (USD)</th>
        <th>Change</th>
        <th>% Change</th>
        <th>Performance Bar</th>
        <th>Market Cap</th>
        <th>Volume</th>
        <th>P/E</th>
    </tr>
    </thead>
    <tbody>
    """
    for rank, (_, row) in enumerate(df.iterrows(), 1):
        pct = row["pct_change"]
        chg = row["change"]
        sign = "▲" if pct >= 0 else "▼"
        cls = "pos-change" if pct >= 0 else "neg-change"
        bar_cls = "bar-pos" if pct >= 0 else "bar-neg"
        bar_w = min(abs(pct) / max_abs_pct * 100, 100)
        pe = f"{row['pe_ratio']:.1f}" if row["pe_ratio"] else "—"
        price_color = "#00d4aa" if pct >= 0 else "#ff4d6d"

        table_html += f"""
        <tr>
            <td style="color:#3d4f6e;font-size:0.75rem;">{rank}</td>
            <td><span class="ticker-badge">{row['ticker']}</span></td>
           <td style="color:#9aa5c0;font-size:0.85rem;">{html.escape(str(row['name'])[:28])}</td>                 
            <td style="font-family:'Space Mono',monospace;font-weight:700;color:{price_color};">${row['price']:.2f}</td>
            <td class="{cls}">{sign} ${abs(chg):.2f}</td>
            <td class="{cls}">{sign} {abs(pct):.2f}%</td>
            <td style="width:120px;padding-right:1.5rem;">
                <div style="background:#1e2d45;border-radius:3px;height:6px;overflow:hidden;">
                    <div class="{bar_cls}" style="width:{bar_w}%;"></div>
                </div>
            </td>
            <td style="color:#9aa5c0;font-size:0.82rem;">{fmt_market_cap(row['market_cap'])}</td>
            <td style="color:#9aa5c0;font-size:0.82rem;">{fmt_volume(row['volume'])}</td>
            <td style="color:#9aa5c0;font-size:0.82rem;">{pe}</td>
        </tr>
        """

    table_html += "</tbody></table></div>"
    components.html(table_html, height=1200, scrolling=True)

# ─── Stock Detail Chart ────────────────────────────────────────────────────────
st.markdown('<div class="section-header">📉 Stock Detail Chart</div>', unsafe_allow_html=True)

col1, col2 = st.columns([3, 1])
with col1:
    chart_ticker = st.selectbox("Select stock to chart:", FLAT_STOCKS, index=FLAT_STOCKS.index("AAPL") if "AAPL" in FLAT_STOCKS else 0)
with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    show_chart = st.button("📈 Load Chart")

if show_chart or "chart_ticker" not in st.session_state or st.session_state.get("prev_ticker") != chart_ticker:
    st.session_state["prev_ticker"] = chart_ticker

    with st.spinner(f"Loading chart for {chart_ticker}..."):
        hist = get_chart_data(chart_ticker, chart_period)

    if not hist.empty:
        fig = go.Figure()

        # Candlestick
        fig.add_trace(go.Candlestick(
            x=hist.index,
            open=hist["Open"], high=hist["High"],
            low=hist["Low"], close=hist["Close"],
            increasing_line_color="#00d4aa",
            decreasing_line_color="#ff4d6d",
            increasing_fillcolor="rgba(0,212,170,0.3)",
            decreasing_fillcolor="rgba(255,77,109,0.3)",
            name="Price"
        ))

        # 20-day MA
        if len(hist) >= 20:
            hist["MA20"] = hist["Close"].rolling(20).mean()
            fig.add_trace(go.Scatter(
                x=hist.index, y=hist["MA20"],
                line=dict(color="#4f8ef7", width=1.5, dash="dot"),
                name="MA20"
            ))

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(17,24,39,0.8)",
            font=dict(family="DM Sans", color="#9aa5c0"),
            xaxis=dict(gridcolor="#1e2d45", showgrid=True, rangeslider=dict(visible=False)),
            yaxis=dict(gridcolor="#1e2d45", showgrid=True, title="Price (USD)"),
            legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="#1e2d45"),
            margin=dict(l=20, r=20, t=40, b=20),
            title=dict(text=f"{chart_ticker} — {chart_period} Price History", font=dict(size=16, color="#e8edf5")),
            height=450,
        )
        st.plotly_chart(fig, use_container_width=True)

        # Stats row
        if not hist.empty:
            s_col1, s_col2, s_col3, s_col4 = st.columns(4)
            latest = hist["Close"].iloc[-1]
            first = hist["Close"].iloc[0]
            period_return = ((latest - first) / first) * 100
            s_col1.metric("Current Price", f"${latest:.2f}")
            s_col2.metric(f"{chart_period} Return", f"{period_return:+.2f}%")
            s_col3.metric("Period High", f"${hist['High'].max():.2f}")
            s_col4.metric("Period Low", f"${hist['Low'].min():.2f}")

# ─── Sector Performance ────────────────────────────────────────────────────────
st.markdown('<div class="section-header">🗂️ Sector Heatmap</div>', unsafe_allow_html=True)

sector_reps = {
    "Tech": ["AAPL", "MSFT", "NVDA"],
    "Finance": ["JPM", "BAC", "GS"],
    "Healthcare": ["JNJ", "UNH", "LLY"],
    "Consumer": ["WMT", "MCD", "NKE"],
    "Energy": ["XOM", "CVX", "COP"],
    "Industrials": ["CAT", "HON", "DE"],
}

with st.spinner("Building sector heatmap..."):
    sector_perf = {}
    for sector, tickers in sector_reps.items():
        pcts = []
        for t in tickers:
            info = get_stock_info(t)
            if info:
                pcts.append(info["pct_change"])
        if pcts:
            sector_perf[sector] = sum(pcts) / len(pcts)

if sector_perf:
    labels = list(sector_perf.keys())
    values = list(sector_perf.values())
    colors = ["#00d4aa" if v >= 0 else "#ff4d6d" for v in values]

    fig2 = go.Figure(go.Bar(
        x=labels, y=values,
        marker_color=colors,
        text=[f"{v:+.2f}%" for v in values],
        textposition="outside",
        textfont=dict(family="Space Mono", size=12, color="#e8edf5"),
    ))
    fig2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(17,24,39,0.8)",
        font=dict(family="DM Sans", color="#9aa5c0"),
        xaxis=dict(gridcolor="#1e2d45"),
        yaxis=dict(gridcolor="#1e2d45", title="Avg % Change"),
        margin=dict(l=20, r=20, t=20, b=20),
        height=300,
        showlegend=False,
    )
    st.plotly_chart(fig2, use_container_width=True)

# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;margin-top:3rem;padding-top:2rem;border-top:1px solid #1e2d45;">
    <p style="font-family:'Space Mono',monospace;font-size:0.7rem;color:#3d4f6e;letter-spacing:2px;">
        STOCKPULSE · BUILT WITH STREAMLIT & YFINANCE · DATA DELAYED 15min
    </p>
    <p style="font-size:0.7rem;color:#2d3a50;margin-top:0.3rem;">
        Not financial advice. For informational purposes only.
    </p>
</div>
""", unsafe_allow_html=True)

