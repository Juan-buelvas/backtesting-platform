import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))


import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from models.arima_model import fit_arima
from models.prophet_model import fit_prophet
from models.monte_carlo import simulate_monte_carlo

st.title("Análisis predictivo")

if "df" not in st.session_state:
    st.info("Selecciona un activo desde el panel principal.")
    st.stop()

df     = st.session_state["df"]
ticker = st.session_state["ticker"]

modelo = st.radio("Modelo predictivo", ["ARIMA", "Prophet", "Monte Carlo"], horizontal=True)
dias   = st.slider("Días a pronosticar", 7, 90, 30)

st.markdown("---")

if modelo == "ARIMA":
    with st.spinner("Ajustando modelo ARIMA..."):
        result = fit_arima(df["Close"], forecast_days=dias)

    c1, c2, c3 = st.columns(3)
    c1.metric("Precio actual",    f"${result['ultimo_precio']}")
    c2.metric(f"Forecast {dias}d", f"${result['precio_forecast_30d']}")
    c3.metric("Cambio esperado",  f"{result['cambio_esperado_pct']}%")
    st.caption(f"Orden ARIMA: {result['order']} — AIC: {result['aic']}")

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df.index[-60:], y=df["Close"].iloc[-60:],
        line=dict(color="#378ADD", width=2), name="Histórico"
    ))
    fig.add_trace(go.Scatter(
        x=result["forecast"].index, y=result["forecast"].values,
        line=dict(color="#EF9F27", width=2, dash="dash"), name="Forecast"
    ))
    fig.add_trace(go.Scatter(
        x=result["upper"].index, y=result["upper"].values,
        line=dict(color="rgba(239,159,39,0.3)", width=1), name="IC Superior"
    ))
    fig.add_trace(go.Scatter(
        x=result["lower"].index, y=result["lower"].values,
        line=dict(color="rgba(239,159,39,0.3)", width=1),
        fill="tonexty", fillcolor="rgba(239,159,39,0.08)", name="IC Inferior"
    ))
    fig.update_layout(
        height=400,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=10, b=0),
        yaxis_title="Precio ($)",
    )
    st.plotly_chart(fig, use_container_width=True)

elif modelo == "Prophet":
    with st.spinner("Ajustando modelo Prophet..."):
        result = fit_prophet(df, forecast_days=dias)

    c1, c2, c3 = st.columns(3)
    c1.metric("Precio actual",    f"${result['ultimo_precio']}")
    c2.metric(f"Forecast {dias}d", f"${result['precio_forecast']}")
    c3.metric("Tendencia",         result["tendencia"].capitalize())

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df.index[-60:], y=df["Close"].iloc[-60:],
        line=dict(color="#378ADD", width=2), name="Histórico"
    ))
    fc = result["forecast_df"]
    fig.add_trace(go.Scatter(
        x=fc["ds"], y=fc["yhat"],
        line=dict(color="#EF9F27", width=2, dash="dash"), name="Forecast"
    ))
    fig.add_trace(go.Scatter(
        x=fc["ds"], y=fc["yhat_upper"],
        line=dict(color="rgba(239,159,39,0.3)", width=1), name="IC Superior"
    ))
    fig.add_trace(go.Scatter(
        x=fc["ds"], y=fc["yhat_lower"],
        line=dict(color="rgba(239,159,39,0.3)", width=1),
        fill="tonexty", fillcolor="rgba(239,159,39,0.08)", name="IC Inferior"
    ))
    fig.update_layout(
        height=400,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=10, b=0),
        yaxis_title="Precio ($)",
    )
    st.plotly_chart(fig, use_container_width=True)

elif modelo == "Monte Carlo":
    sims = st.select_slider("Simulaciones", [100, 500, 1000, 5000], value=1000)
    with st.spinner(f"Ejecutando {sims} simulaciones..."):
        result = simulate_monte_carlo(df, days=dias, simulations=sims)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Precio actual",    f"${result['ultimo_precio']}")
    c2.metric("Precio mediano",   f"${result['precio_mediano']}")
    c3.metric("Prob. ganancia",   f"{result['prob_ganancia']}%")
    c4.metric("Retorno esperado", f"{result['retorno_esperado']}%")

    fig = go.Figure()
    paths = result["price_paths"]
    mostrar = min(200, sims)
    for i in range(mostrar):
        fig.add_trace(go.Scatter(
            y=paths[:, i],
            line=dict(color="rgba(55,138,221,0.05)", width=1),
            showlegend=False
        ))
    fig.add_trace(go.Scatter(
        y=paths.mean(axis=1),
        line=dict(color="#EF9F27", width=2.5),
        name="Precio medio"
    ))
    fig.add_hline(y=result["ultimo_precio"],
                  line_dash="dash", line_color="rgba(128,128,128,0.5)",
                  annotation_text="Precio actual")
    fig.update_layout(
        height=420,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=10, b=0),
        yaxis_title="Precio ($)",
        xaxis_title="Días",
    )
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    c1.metric("Percentil 5%  (peor escenario)",    f"${result['percentil_5']}")
    c2.metric("Percentil 95% (mejor escenario)",   f"${result['percentil_95']}")
    