import pandas as pd
import numpy as np
from prophet import Prophet
import warnings
warnings.filterwarnings("ignore")

def fit_prophet(df: pd.DataFrame,
                forecast_days: int = 30) -> dict:
    """
    Ajusta un modelo Prophet y genera pronóstico con estacionalidad.
    
    Prophet detecta automáticamente:
    - Tendencia a largo plazo
    - Estacionalidad semanal y anual
    - Días festivos (opcional)
    
    Args:
        df           : DataFrame OHLCV con índice de fechas
        forecast_days: días a pronosticar
    """
    # Prophet requiere columnas 'ds' (fecha) y 'y' (valor)
    prophet_df = pd.DataFrame({
        "ds": df.index,
        "y":  df["Close"].values
    })

    model = Prophet(
        daily_seasonality=False,
        weekly_seasonality=True,
        yearly_seasonality=True,
        changepoint_prior_scale=0.05,
        interval_width=0.95,
    )
    model.fit(prophet_df)

    # Crea DataFrame de fechas futuras
    future = model.make_future_dataframe(
        periods=forecast_days,
        freq="B"  # días hábiles
    )
    forecast = model.predict(future)

    # Separa histórico de pronóstico
    historico  = forecast[forecast["ds"] <= prophet_df["ds"].max()]
    pronostico = forecast[forecast["ds"] >  prophet_df["ds"].max()]

    ultimo_precio    = float(df["Close"].iloc[-1])
    precio_forecast  = float(pronostico["yhat"].iloc[-1])

    return {
        "forecast_df":       pronostico[["ds", "yhat", "yhat_lower", "yhat_upper"]],
        "historico_df":      historico[["ds", "yhat", "yhat_lower", "yhat_upper"]],
        "ultimo_precio":     round(ultimo_precio, 2),
        "precio_forecast":   round(precio_forecast, 2),
        "cambio_esperado_pct": round(
            (precio_forecast / ultimo_precio - 1) * 100, 2
        ),
        "tendencia":         "alcista" if precio_forecast > ultimo_precio else "bajista",
    }
