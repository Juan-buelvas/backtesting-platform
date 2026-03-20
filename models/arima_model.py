import pandas as pd
import numpy as np
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller
import warnings
warnings.filterwarnings("ignore")

def find_arima_order(series: pd.Series) -> tuple:
    """
    Determina automáticamente el orden (p,d,q) del modelo ARIMA.
    - d: número de diferenciaciones para lograr estacionariedad
    - p: lags AR (fijado en 2 como punto de partida robusto)
    - q: lags MA (fijado en 2)
    """
    d = 0
    temp = series.copy()
    while adfuller(temp.dropna())[1] > 0.05 and d < 3:
        temp = temp.diff().dropna()
        d += 1
    return (2, d, 2)

def fit_arima(series: pd.Series,
              forecast_days: int = 30) -> dict:
    """
    Ajusta un modelo ARIMA y genera pronóstico.
    
    Args:
        series       : Serie de precios de cierre
        forecast_days: días a pronosticar hacia adelante
    
    Returns:
        Diccionario con modelo, forecast y bandas de confianza
    """
    order = find_arima_order(series)
    model = ARIMA(series, order=order)
    fitted = model.fit()

    # Genera pronóstico con intervalos de confianza al 95%
    forecast_result = fitted.get_forecast(steps=forecast_days)
    forecast_mean   = forecast_result.predicted_mean
    conf_int        = forecast_result.conf_int(alpha=0.05)

    # Crea índice de fechas futuras
    last_date    = series.index[-1]
    future_dates = pd.bdate_range(start=last_date, periods=forecast_days + 1)[1:]

    forecast_series = pd.Series(forecast_mean.values, index=future_dates)
    upper_series    = pd.Series(conf_int.iloc[:, 1].values, index=future_dates)
    lower_series    = pd.Series(conf_int.iloc[:, 0].values, index=future_dates)

    return {
        "order":    order,
        "aic":      round(fitted.aic, 2),
        "forecast": forecast_series,
        "upper":    upper_series,
        "lower":    lower_series,
        "ultimo_precio": round(float(series.iloc[-1]), 2),
        "precio_forecast_30d": round(float(forecast_series.iloc[-1]), 2),
        "cambio_esperado_pct": round(
            float((forecast_series.iloc[-1] / series.iloc[-1] - 1) * 100), 2
        ),
    }
