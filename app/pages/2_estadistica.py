import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))


import streamlit as st
import plotly.graph_objects as go
import plotly.figure_factory as ff
import pandas as pd
from core.statistics import (
    descriptive_stats, normality_test, stationarity_test,
    value_at_risk, cumulative_return, rolling_volatility,
    autocorrelation, correlation_matrix
)
from core.data_loader import download_data
from core.data_cleaner import clean_ohlcv, add_returns

st.title("Análisis estadístico")

if "df" not in st.session_state:
    st.info("Selecciona un activo desde el panel principal.")
    st.stop()

df     = st.session_state["df"]
ticker = st.session_state["ticker"]

# ─── DESCRIPTIVO ──────────────────────────────────────────────

st.markdown("### Estadísticas descriptivas")
desc = descriptive_stats(df["returns"])

c1, c2, c3, c4 = st.columns(4)
c1.metric("Media diaria",       f"{desc['media']*100:.4f}%")
c2.metric("Volatilidad anual",  f"{desc['volatilidad_anual']}%")
c3.metric("Skewness",           f"{desc['skewness']}")
c4.metric("Kurtosis",           f"{desc['kurtosis']}")

# ─── DISTRIBUCIÓN DE RETORNOS ─────────────────────────────────

st.markdown("### Distribución de retornos diarios")
returns_clean = df["returns"].dropna().values * 100

fig_dist = ff.create_distplot(
    [returns_clean], [ticker],
    colors=["#378ADD"],
    bin_size=0.3,
    show_rug=False
)
fig_dist.update_layout(
    height=350,
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    margin=dict(l=0, r=0, t=10, b=0),
    showlegend=False,
    xaxis_title="Retorno diario (%)",
)
st.plotly_chart(fig_dist, use_container_width=True)

# ─── TESTS ESTADÍSTICOS ───────────────────────────────────────

st.markdown("### Tests estadísticos")
col1, col2 = st.columns(2)

with col1:
    norm = normality_test(df["returns"])
    st.markdown("**Test de normalidad (Shapiro-Wilk)**")
    st.metric("p-value", norm["p_value"],
        "Distribución normal" if norm["es_normal"] else "No normal (colas gordas)")

with col2:
    stat = stationarity_test(df["Close"])
    st.markdown("**Test de estacionariedad (ADF)**")
    st.metric("p-value", stat["p_value"],
        "Serie estacionaria" if stat["es_estacionaria"] else "Serie no estacionaria")

# ─── VALUE AT RISK ────────────────────────────────────────────

st.markdown("### Value at Risk")
capital = st.slider("Capital en cuenta ($)", 1000, 100000, 10000, 1000)

col1, col2 = st.columns(2)
for conf, col in [(0.95, col1), (0.99, col2)]:
    var = value_at_risk(df["returns"], confidence=conf, capital=capital)
    with col:
        st.markdown(f"**Confianza {var['confidence']}**")
        st.metric("VaR histórico",  f"{var['var_historico_pct']}%",
                  f"-${var['var_historico_usd']:,.2f}")
        st.metric("CVaR (Expected Shortfall)", f"{var['cvar_pct']}%",
                  f"-${var['cvar_usd']:,.2f}")

# ─── VOLATILIDAD MÓVIL ────────────────────────────────────────

st.markdown("### Volatilidad móvil (21 días)")
vol_rolling = rolling_volatility(df["returns"])
fig_vol = go.Figure()
fig_vol.add_trace(go.Scatter(
    x=df.index, y=vol_rolling,
    fill="tozeroy",
    fillcolor="rgba(55,138,221,0.1)",
    line=dict(color="#378ADD", width=1.5),
    name="Volatilidad anualizada %"
))
fig_vol.update_layout(
    height=300,
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    margin=dict(l=0, r=0, t=10, b=0),
    yaxis_title="Volatilidad (%)",
)
st.plotly_chart(fig_vol, use_container_width=True)

# ─── CORRELACIÓN MULTI-ACTIVO ─────────────────────────────────

st.markdown("### Correlación entre activos")
activos_corr = st.multiselect(
    "Selecciona activos para comparar",
    ["AAPL", "TSLA", "NVDA", "MSFT", "BTC-USD", "SPY", "GLD", "EURUSD=X"],
    default=["AAPL", "TSLA", "SPY"]
)

if len(activos_corr) >= 2:
    with st.spinner("Calculando correlaciones..."):
        datos = {}
        for t in activos_corr:
            try:
                d = download_data(t, "1Y")
                datos[t] = clean_ohlcv(d)
            except:
                pass
        if len(datos) >= 2:
            corr = correlation_matrix(datos)
            fig_corr = go.Figure(data=go.Heatmap(
                z=corr.values,
                x=corr.columns.tolist(),
                y=corr.index.tolist(),
                colorscale="RdBu_r",
                zmid=0,
                text=corr.round(2).values,
                texttemplate="%{text}",
                textfont={"size": 13},
            ))
            fig_corr.update_layout(
                height=350,
                margin=dict(l=0, r=0, t=10, b=0),
                paper_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig_corr, use_container_width=True)
            