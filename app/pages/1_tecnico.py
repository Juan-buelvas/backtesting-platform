import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from core import indicators as ind

st.title("Análisis técnico completo")

# Toma los datos cargados en main.py via session_state
if "df" not in st.session_state:
    st.info("Selecciona un activo desde el panel principal.")
    st.stop()

df     = st.session_state["df"]
ticker = st.session_state["ticker"]

# ─── SELECTOR DE INDICADORES ──────────────────────────────────

st.sidebar.markdown("### Indicadores")
show_ema   = st.sidebar.toggle("EMA 9/21/50", value=True)
show_bb    = st.sidebar.toggle("Bandas de Bollinger", value=True)
show_sar   = st.sidebar.toggle("Parabolic SAR", value=False)
show_rsi   = st.sidebar.toggle("RSI", value=True)
show_macd  = st.sidebar.toggle("MACD", value=True)
show_stoch = st.sidebar.toggle("Estocástico", value=False)
show_cci   = st.sidebar.toggle("CCI", value=False)
show_adx   = st.sidebar.toggle("ADX", value=False)
show_obv   = st.sidebar.toggle("OBV", value=False)
show_mfi   = st.sidebar.toggle("MFI", value=False)

# Calcula todos los indicadores
ema9  = ind.ema(df["Close"], 9)
ema21 = ind.ema(df["Close"], 21)
ema50 = ind.ema(df["Close"], 50)
bb    = ind.bollinger_bands(df["Close"])
sar   = ind.parabolic_sar(df)
rsi   = ind.rsi(df["Close"])
macd  = ind.macd(df["Close"])
stoch = ind.stochastic(df)
cci   = ind.cci(df)
adx   = ind.adx(df)
obv   = ind.obv(df)
mfi   = ind.mfi(df)

# Determina cuántas filas necesita el gráfico
rows       = [1]
row_map    = {}
next_row   = 2
for name, show in [("rsi", show_rsi), ("macd", show_macd),
                   ("stoch", show_stoch), ("cci", show_cci),
                   ("adx", show_adx), ("obv", show_obv), ("mfi", show_mfi)]:
    if show:
        row_map[name] = next_row
        next_row += 1

n_rows      = next_row - 1
row_heights = [0.5] + [round(0.5 / max(n_rows - 1, 1), 2)] * (n_rows - 1)

fig = make_subplots(
    rows=n_rows, cols=1,
    shared_xaxes=True,
    row_heights=row_heights,
    vertical_spacing=0.03
)

# Velas
fig.add_trace(go.Candlestick(
    x=df.index, open=df["Open"], high=df["High"],
    low=df["Low"], close=df["Close"], name=ticker,
    increasing_line_color="#1D9E75",
    decreasing_line_color="#E24B4A"
), row=1, col=1)

# EMAs
if show_ema:
    for ema_s, color, name in [
        (ema9,  "#EF9F27", "EMA 9"),
        (ema21, "#378ADD", "EMA 21"),
        (ema50, "#D4537E", "EMA 50"),
    ]:
        fig.add_trace(go.Scatter(x=df.index, y=ema_s,
            line=dict(color=color, width=1.5), name=name), row=1, col=1)

# Bollinger
if show_bb:
    fig.add_trace(go.Scatter(x=df.index, y=bb["bb_upper"],
        line=dict(color="rgba(55,138,221,0.4)", width=1), name="BB Upper"), row=1, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=bb["bb_lower"],
        line=dict(color="rgba(55,138,221,0.4)", width=1),
        fill="tonexty", fillcolor="rgba(55,138,221,0.05)", name="BB Lower"), row=1, col=1)

# SAR
if show_sar:
    fig.add_trace(go.Scatter(x=df.index, y=sar,
        mode="markers", marker=dict(size=3, color="#7F77DD"),
        name="SAR"), row=1, col=1)

# Indicadores en subplots
def add_subplot(name, traces):
    if name in row_map:
        r = row_map[name]
        for trace in traces:
            fig.add_trace(trace, row=r, col=1)
        fig.update_yaxes(title_text=name.upper(), row=r, col=1,
                         title_font=dict(size=10))

add_subplot("rsi", [
    go.Scatter(x=df.index, y=rsi, line=dict(color="#378ADD", width=1.5), name="RSI"),
    go.Scatter(x=df.index, y=[70]*len(df), line=dict(color="#E24B4A", width=0.8, dash="dash"), name="OB"),
    go.Scatter(x=df.index, y=[30]*len(df), line=dict(color="#1D9E75", width=0.8, dash="dash"), name="OS"),
])
add_subplot("macd", [
    go.Scatter(x=df.index, y=macd["macd"],   line=dict(color="#378ADD", width=1.5), name="MACD"),
    go.Scatter(x=df.index, y=macd["signal"], line=dict(color="#EF9F27", width=1.5), name="Señal"),
    go.Bar(x=df.index, y=macd["histogram"],  name="Histograma",
           marker_color=["#1D9E75" if v >= 0 else "#E24B4A" for v in macd["histogram"]]),
])
add_subplot("stoch", [
    go.Scatter(x=df.index, y=stoch["stoch_k"], line=dict(color="#378ADD", width=1.5), name="%K"),
    go.Scatter(x=df.index, y=stoch["stoch_d"], line=dict(color="#EF9F27", width=1.5), name="%D"),
])
add_subplot("cci",  [go.Scatter(x=df.index, y=cci, line=dict(color="#7F77DD", width=1.5), name="CCI")])
add_subplot("adx",  [go.Scatter(x=df.index, y=adx, line=dict(color="#D4537E", width=1.5), name="ADX")])
add_subplot("obv",  [go.Scatter(x=df.index, y=obv, line=dict(color="#1D9E75", width=1.5), name="OBV")])
add_subplot("mfi",  [go.Scatter(x=df.index, y=mfi, line=dict(color="#EF9F27", width=1.5), name="MFI")])

fig.update_layout(
    height=700,
    showlegend=True,
    xaxis_rangeslider_visible=False,
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    margin=dict(l=0, r=0, t=10, b=0),
)
fig.update_yaxes(showgrid=True, gridcolor="rgba(128,128,128,0.1)")
fig.update_xaxes(showgrid=False)
st.plotly_chart(fig, use_container_width=True)

# ─── TABLA DE SEÑALES ACTUALES ────────────────────────────────

st.markdown("### Señales actuales")

def semaforo(valor, compra, venta):
    if valor <= compra:
        return "🟢 Compra"
    elif valor >= venta:
        return "🔴 Venta"
    return "🟡 Neutral"

señales = {
    "RSI (14)":       (round(float(rsi.iloc[-1]), 2),   semaforo(rsi.iloc[-1], 30, 70)),
    "Estocástico %K": (round(float(stoch["stoch_k"].iloc[-1]), 2), semaforo(stoch["stoch_k"].iloc[-1], 20, 80)),
    "CCI (20)":       (round(float(cci.iloc[-1]), 2),   semaforo(cci.iloc[-1], -100, 100)),
    "MFI (14)":       (round(float(mfi.iloc[-1]), 2),   semaforo(mfi.iloc[-1], 20, 80)),
    "ADX (14)":       (round(float(adx.iloc[-1]), 2),   "🟢 Tendencia fuerte" if adx.iloc[-1] > 25 else "🟡 Sin tendencia"),
}

col1, col2 = st.columns(2)
for i, (nombre, (valor, señal)) in enumerate(señales.items()):
    col = col1 if i % 2 == 0 else col2
    col.metric(nombre, valor, señal)
    