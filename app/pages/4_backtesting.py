
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))


import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from core.backtester import run_backtest

st.title("Backtesting de estrategias")

if "df" not in st.session_state:
    st.info("Selecciona un activo desde el panel principal.")
    st.stop()

df     = st.session_state["df"]
ticker = st.session_state["ticker"]

# ─── CONFIGURACIÓN ────────────────────────────────────────────

col1, col2, col3 = st.columns(3)
with col1:
    estrategia = st.selectbox("Estrategia", ["rsi_macd", "bollinger", "ema_cross"])
with col2:
    capital = st.number_input("Capital inicial ($)", 1000, 1000000, 10000, 1000)
with col3:
    st.markdown("&nbsp;")
    correr = st.button("▶ Ejecutar backtest", use_container_width=True, type="primary")

st.markdown("---")

if correr or "backtest_result" not in st.session_state:
    with st.spinner("Ejecutando backtest..."):
        resultado = run_backtest(df, strategy=estrategia, initial_capital=capital)
        st.session_state["backtest_result"] = resultado

resultado = st.session_state.get("backtest_result")
if resultado is None:
    st.stop()

m = resultado["metricas"]
t = resultado["trades"]
e = resultado["equity"]

# ─── KPIs ─────────────────────────────────────────────────────

k1, k2, k3, k4 = st.columns(4)
k1.metric("Capital final",    f"${m['capital_final']:,.2f}",
          f"{m['retorno_total']:+.2f}%")
k2.metric("vs Buy & Hold",    f"{m['benchmark_bh']:+.2f}%",
          f"{m['retorno_total'] - m['benchmark_bh']:+.2f}% diferencia")
k3.metric("Sharpe Ratio",     f"{m['sharpe']}")
k4.metric("Max Drawdown",     f"{m['max_drawdown']}%")

k5, k6, k7, k8 = st.columns(4)
k5.metric("Total trades",     f"{m['total_trades']}")
k6.metric("Win Rate",         f"{m['win_rate']}%")
k7.metric("Profit Factor",    f"{m['profit_factor']}")
k8.metric("Expectancy",       f"${m['expectancy']}")

st.markdown("---")

# ─── CURVA DE EQUIDAD ─────────────────────────────────────────

st.markdown("### Curva de equidad vs benchmark")

bh_equity = capital * (df["Close"] / df["Close"].iloc[0])

fig = go.Figure()
fig.add_trace(go.Scatter(
    x=e.index, y=e.values,
    line=dict(color="#1D9E75", width=2),
    fill="tozeroy",
    fillcolor="rgba(29,158,117,0.05)",
    name="Estrategia"
))
fig.add_trace(go.Scatter(
    x=bh_equity.index, y=bh_equity.values,
    line=dict(color="#888780", width=1.5, dash="dot"),
    name="Buy & Hold"
))
fig.update_layout(
    height=350,
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    margin=dict(l=0, r=0, t=10, b=0),
    yaxis_title="Capital ($)",
)
fig.update_yaxes(showgrid=True, gridcolor="rgba(128,128,128,0.1)")
st.plotly_chart(fig, use_container_width=True)

# ─── TABLA DE TRADES ──────────────────────────────────────────

st.markdown("### Registro de operaciones")

if len(t) > 0:
    def color_pnl(val):
        color = "#1D9E75" if val > 0 else "#E24B4A"
        return f"color: {color}"

    st.dataframe(
        t.style.applymap(color_pnl, subset=["pnl"]),
        use_container_width=True,
        height=300
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Mejor trade",  f"${t['pnl'].max():,.2f}")
    col2.metric("Peor trade",   f"${t['pnl'].min():,.2f}")
    col3.metric("PnL promedio", f"${t['pnl'].mean():,.2f}")
else:
    st.info("No se generaron trades con esta estrategia en el período seleccionado.")
    
# ─── DESCARGA DE REPORTE PDF ──────────────────────────────────

st.markdown("---")
st.markdown("### Descargar reporte")

if len(t) > 0:
    if st.button("Generar reporte PDF", type="primary", use_container_width=True):
        with st.spinner("Generando reporte PDF..."):
            from reports.pdf_generator import generar_reporte
            pdf_bytes = generar_reporte(
                ticker   = ticker,
                periodo  = st.session_state.get("periodo", "1Y"),
                df       = df,
                metricas = m,
                trades   = t,
                equity   = e,
                returns  = resultado["returns"],
            )
            st.download_button(
                label     = "Descargar PDF",
                data      = pdf_bytes,
                file_name = f"reporte_{ticker}_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.pdf",
                mime      = "application/pdf",
                use_container_width=True,
            )
