import pandas as pd
import numpy as np

def clean_ohlcv(df: pd.DataFrame) -> pd.DataFrame:
    """
    Limpia y valida un DataFrame OHLCV.
    - Elimina filas con valores nulos
    - Elimina filas con precios negativos o cero
    - Elimina duplicados en el índice
    - Ordena por fecha ascendente
    """
    df = df.copy()

    # Elimina duplicados en el índice de fechas
    df = df[~df.index.duplicated(keep="last")]

    # Ordena por fecha
    df = df.sort_index(ascending=True)

    # Elimina filas con nulos
    df = df.dropna()

    # Elimina filas con precios inválidos (cero o negativos)
    price_cols = ["Open", "High", "Low", "Close"]
    df = df[(df[price_cols] > 0).all(axis=1)]

    # Elimina filas donde High < Low (error de datos)
    df = df[df["High"] >= df["Low"]]

    return df

def add_returns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Agrega columnas de retornos al DataFrame.
    - returns: retorno simple diario
    - log_returns: retorno logarítmico diario
    """
    df = df.copy()
    df["returns"]     = df["Close"].pct_change()
    df["log_returns"] = np.log(df["Close"] / df["Close"].shift(1))
    df = df.dropna()
    return df

def get_summary(df: pd.DataFrame, ticker: str) -> dict:
    """
    Genera un resumen estadístico del activo.
    """
    returns = df["Close"].pct_change().dropna()

    return {
        "ticker":       ticker,
        "registros":    len(df),
        "fecha_inicio": str(df.index[0].date()),
        "fecha_fin":    str(df.index[-1].date()),
        "precio_actual":round(float(df["Close"].iloc[-1]), 2),
        "precio_min":   round(float(df["Close"].min()), 2),
        "precio_max":   round(float(df["Close"].max()), 2),
        "retorno_total":round(float((df["Close"].iloc[-1] / df["Close"].iloc[0] - 1) * 100), 2),
        "volatilidad":  round(float(returns.std() * np.sqrt(252) * 100), 2),
    }