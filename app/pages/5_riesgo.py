import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))


import streamlit as st
import plotly.graph_objects as go
import numpy as np
import pandas as pd
from core.statistics import value_at_risk, rolling_volatility
from core.risk import calculate_lot_size, sharpe_ratio, max_drawdown
from models.monte_carlo import simulate_monte_carlo

st.title("Gestión de riesgo y portafolio")

if "df" not in st.session_state:
    st.info("Selecciona un activo desde el panel principal.")
    st.stop()

df     = st.session_state["df"]
ticker = st.session_state["ticker"]

# ─── CALCULADORA DE LOT SIZE ──────────────────────────────────

st.markdown("### Calculadora de tamaño de posición")

col1, col2, col3 = st.columns(3)
with col1:
    capital_calc = st.number_input("Capital ($)", 1000, 1000000, 10000, 500)
with col2:
    riesgo_pct = st.slider("Riesgo por trade (%)", 0.5, 5.0, 2.0, 0.5) / 100
with col3:
    atr_mult = st.slider("Multiplicador ATR (SL)", 1.0, 3.0, 1.5, 0.5)

from core import indicators as ind
atr_val     = float(ind.atr(df).iloc[-1])
precio_act  = float(df["Close"].iloc[-1])
lot_size    = calculate_lot_size(capital_calc, riesgo_pct, atr_val, precio_act, atr_mult)
stop_dist   = atr_val * atr_mult
riesgo_usd  = capital_calc * riesgo_pct
tp_dist     = atr_val * atr_mult * 2

c1, c2, c3, c4 = st.columns(4)
c1.metric("Lot size recomendado",  f"{lot_size:.2f} unidades")
c2.metric("Riesgo en USD",         f"${riesgo_usd:,.2f}")
c3.metric("Stop Loss",             f"${precio_act - stop_dist:.2f}  (-{stop_dist:.2f})")
c4.metric("Take Profit",           f"${precio_act + tp_dist:.2f}  (+{tp_dist:.2f})")

st.markdown("---")

# ─── VAR Y CVAR ───────────────────────────────────────────────

st.markdown("### Value at Risk dinámico")
capital_var = st.slider("Capital para VaR ($)", 1000, 100000, 10000, 1000)

col1, col2 = st.columns(2)
for conf, col in [(0.95, col1), (0.99, col2)]:
    var = value_at_risk(df["returns"], confidence=conf, capital=capital_var)
    with col:
        st.markdown(f"**Confianza {var['confidence']}**")
        st.metric("VaR diario",   f"{var['var_historico_pct']}%",
                  f"-${var['var_historico_usd']:,.2f}")
        st.metric("CVaR diario",  f"{var['cvar_pct']}%",
                  f"-${var['cvar_usd']:,.2f}")

st.markdown("---")

# ─── MONTE CARLO RIESGO ───────────────────────────────────────

st.markdown("### Simulación Monte Carlo — análisis de riesgo")

col1, col2 = st.columns([2, 1])
with col1:
    dias_mc = st.slider("Horizonte (días)", 30, 365, 252)
with col2:
    capital_mc = st.number_input("Capital ($) ", 1000, 1000000, 10000, 1000)

with st.spinner("Simulando..."):
    mc = simulate_monte_carlo(df, days=dias_mc, simulations=1000)

final_prices   = mc["price_paths"][-1]
final_capitals = (final_prices / mc["ultimo_precio"]) * capital_mc

c1, c2, c3, c4 = st.columns(4)
c1.metric("Prob. ganancia",     f"{mc['prob_ganancia']}%")
c2.metric("Capital esperado",   f"${np.mean(final_capitals):,.0f}")
c3.metric("Peor escenario 5%",  f"${np.percentile(final_capitals, 5):,.0f}")
c4.metric("Mejor escenario 95%",f"${np.percentile(final_capitals, 95):,.0f}")

# Histograma de resultados
fig = go.Figure()
fig.add_trace(go.Histogram(
    x=final_capitals,
    nbinsx=50,
    marker_color="#378ADD",
    opacity=0.7,
    name="Distribución de capitales"
))
fig.add_vline(x=capital_mc,
              line_dash="dash", line_color="#E24B4A",
              annotation_text="Capital inicial")
fig.add_vline(x=float(np.mean(final_capitals)),
              line_dash="dash", line_color="#1D9E75",
              annotation_text="Media")
fig.update_layout(
    height=320,
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    margin=dict(l=0, r=0, t=10, b=0),
    xaxis_title="Capital final ($)",
    yaxis_title="Frecuencia",
)
st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# ─── FRONTERA EFICIENTE SIMPLIFICADA ──────────────────────────

st.markdown("### Kelly Criterion — fracción óptima de capital")
st.caption("¿Qué porcentaje del capital apostar en cada trade para maximizar crecimiento a largo plazo?")

win_rate_k  = st.slider("Win rate (%)", 30, 80, 55) / 100
rr_ratio    = st.slider("Risk/Reward ratio", 1.0, 5.0, 2.0, 0.5)
kelly_full  = win_rate_k - (1 - win_rate_k) / rr_ratio
kelly_half  = kelly_full / 2

c1, c2, c3 = st.columns(3)
c1.metric("Kelly completo",    f"{kelly_full*100:.1f}%",
          "Agresivo — riesgo alto")
c2.metric("Half Kelly (recomendado)", f"{kelly_half*100:.1f}%",
          "Conservador — más estable")
c3.metric("En USD (capital actual)",  f"${kelly_half * capital_mc:,.0f}",
          "Por operación")
