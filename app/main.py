import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
import time

st.set_page_config(
    page_title="Backtesting Platform",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── SIDEBAR ──────────────────────────────────────────────────

st.sidebar.title("📈 Backtesting Platform")
st.sidebar.markdown("---")

# Selector de categoría y activo
categoria = st.sidebar.selectbox("Categoría", [
    "Acciones", "Cripto", "Forex", "Índices", "Personalizado"
])

activos_map = {
    "Acciones": ["AAPL", "TSLA", "NVDA", "MSFT", "AMZN", "GOOGL", "META"],
    "Cripto":   ["BTC-USD", "ETH-USD", "SOL-USD", "BNB-USD"],
    "Forex":    ["EURUSD=X", "GBPUSD=X", "USDJPY=X", "USDCOP=X"],
    "Índices":  ["SPY", "QQQ", "^GSPC", "^IXIC", "^DJI"],
}

if categoria == "Personalizado":
    ticker = st.sidebar.text_input("Ingresa ticker", "AAPL").upper()
else:
    ticker = st.sidebar.selectbox("Activo", activos_map[categoria])

# Selector de período
periodo = st.sidebar.selectbox(
    "Período", ["1D", "1M", "3M", "6M", "1Y", "3Y", "5Y"], index=4
)

# Auto-refresh
st.sidebar.markdown("---")
auto_refresh = st.sidebar.toggle("Auto-refresh", value=False)
intervalo    = st.sidebar.selectbox("Intervalo", [5, 15, 30, 60], index=1)

# Botón de actualización manual
force_refresh = st.sidebar.button("🔄 Actualizar datos", use_container_width=True)

st.sidebar.markdown("---")
st.sidebar.caption(f"Última actualización: {time.strftime('%H:%M:%S')}")
st.sidebar.caption("Datos: Yahoo Finance (15 min delay)")

# ─── CARGA DE DATOS ───────────────────────────────────────────

@st.cache_data(ttl=900)
def cargar_datos(ticker: str, periodo: str):
    from core.data_loader import download_data, get_ticker_info
    from core.data_cleaner import clean_ohlcv, add_returns
    df   = download_data(ticker, periodo, force_refresh=False)
    df   = clean_ohlcv(df)
    df   = add_returns(df)
    info = get_ticker_info(ticker)
    return df, info

if force_refresh:
    st.cache_data.clear()

try:
    df, info = cargar_datos(ticker, periodo)
except Exception as e:
    st.error(f"No se pudieron cargar datos para '{ticker}'. Verifica el ticker.")
    st.stop()

st.session_state["df"]     = df
st.session_state["ticker"] = ticker
st.session_state["periodo"] = periodo
# ─── HEADER ───────────────────────────────────────────────────

col1, col2 = st.columns([3, 1])
with col1:
    precio_actual = df["Close"].iloc[-1]
    precio_anterior = df["Close"].iloc[-2]
    cambio     = precio_actual - precio_anterior
    cambio_pct = (cambio / precio_anterior) * 100
    flecha     = "▲" if cambio >= 0 else "▼"
    color      = "green" if cambio >= 0 else "red"
    st.markdown(f"## {info['name']} &nbsp; `{ticker}`")
    st.markdown(
        f"<span style='font-size:28px;font-weight:500'>${precio_actual:.2f}</span> "
        f"<span style='color:{color};font-size:16px'>{flecha} {cambio:+.2f} ({cambio_pct:+.2f}%)</span>",
        unsafe_allow_html=True
    )
with col2:
    st.markdown(f"**Sector:** {info['sector']}")
    st.markdown(f"**Moneda:** {info['currency']}")
    st.markdown(f"**Bolsa:** {info['exchange']}")

st.markdown("---")

# ─── KPIs ─────────────────────────────────────────────────────

from core.statistics import cumulative_return
from core import indicators as ind

retorno_acum = cumulative_return(df).iloc[-1]
volatilidad  = df["returns"].std() * (252 ** 0.5) * 100
rsi_val      = ind.rsi(df["Close"]).iloc[-1]
atr_val      = ind.atr(df).iloc[-1]

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Precio actual",    f"${precio_actual:.2f}",  f"{cambio_pct:+.2f}%")
k2.metric(f"Retorno {periodo}", f"{retorno_acum:.2f}%")
k3.metric("Volatilidad anual", f"{volatilidad:.1f}%")
k4.metric("RSI (14)",          f"{rsi_val:.1f}",
          "Sobrevendido" if rsi_val < 30 else ("Sobrecomprado" if rsi_val > 70 else "Neutral"))
k5.metric("ATR (14)",          f"${atr_val:.2f}")

st.markdown("---")

# ─── GRÁFICA PRINCIPAL ────────────────────────────────────────

import plotly.graph_objects as go
from plotly.subplots import make_subplots

tab1, tab2 = st.tabs(["📊 Velas + Indicadores", "📈 Retorno acumulado"])

with tab1:
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        row_heights=[0.7, 0.3],
        vertical_spacing=0.05
    )

    # Velas japonesas
    fig.add_trace(go.Candlestick(
        x=df.index, open=df["Open"], high=df["High"],
        low=df["Low"], close=df["Close"],
        name=ticker,
        increasing_line_color="#1D9E75",
        decreasing_line_color="#E24B4A"
    ), row=1, col=1)

    # Bandas de Bollinger
    bb = ind.bollinger_bands(df["Close"])
    fig.add_trace(go.Scatter(x=df.index, y=bb["bb_upper"],
        line=dict(color="rgba(55,138,221,0.4)", width=1), name="BB Upper"), row=1, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=bb["bb_lower"],
        line=dict(color="rgba(55,138,221,0.4)", width=1),
        fill="tonexty", fillcolor="rgba(55,138,221,0.05)", name="BB Lower"), row=1, col=1)

    # EMA 20
    ema20 = ind.ema(df["Close"], 20)
    fig.add_trace(go.Scatter(x=df.index, y=ema20,
        line=dict(color="#EF9F27", width=1.5), name="EMA 20"), row=1, col=1)

    # Volumen
    colors = ["#1D9E75" if c >= o else "#E24B4A"
              for c, o in zip(df["Close"], df["Open"])]
    fig.add_trace(go.Bar(x=df.index, y=df["Volume"],
        marker_color=colors, name="Volumen", opacity=0.6), row=2, col=1)

    fig.update_layout(
        height=550, showlegend=True,
        xaxis_rangeslider_visible=False,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=10, b=0),
    )
    fig.update_yaxes(showgrid=True, gridcolor="rgba(128,128,128,0.1)")
    fig.update_xaxes(showgrid=False)
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    cum_ret = cumulative_return(df)
    fig2 = go.Figure()
    color_line = "#1D9E75" if cum_ret.iloc[-1] >= 0 else "#E24B4A"
    fig2.add_trace(go.Scatter(
        x=cum_ret.index, y=cum_ret.values,
        fill="tozeroy",
        fillcolor=f"rgba(29,158,117,0.1)" if cum_ret.iloc[-1] >= 0 else "rgba(226,75,74,0.1)",
        line=dict(color=color_line, width=2),
        name=f"Retorno acumulado {ticker}"
    ))
    fig2.add_hline(y=0, line_dash="dash", line_color="rgba(128,128,128,0.4)")
    fig2.update_layout(
        height=400,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        yaxis_title="Retorno (%)",
        margin=dict(l=0, r=0, t=10, b=0),
    )
    fig2.update_yaxes(showgrid=True, gridcolor="rgba(128,128,128,0.1)")
    st.plotly_chart(fig2, use_container_width=True)

# ─── AUTO-REFRESH ─────────────────────────────────────────────

if auto_refresh:
    time.sleep(intervalo * 60)
    st.rerun()
    
