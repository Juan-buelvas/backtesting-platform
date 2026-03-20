import pandas as pd
import numpy as np
from scipy import stats

# ─── ANÁLISIS DESCRIPTIVO ─────────────────────────────────────

def descriptive_stats(returns: pd.Series) -> dict:
    """
    Estadísticas descriptivas completas de los retornos.
    """
    return {
        "media":        round(float(returns.mean()), 6),
        "mediana":      round(float(returns.median()), 6),
        "desv_std":     round(float(returns.std()), 6),
        "skewness":     round(float(returns.skew()), 4),
        "kurtosis":     round(float(returns.kurtosis()), 4),
        "min":          round(float(returns.min()), 6),
        "max":          round(float(returns.max()), 6),
        "volatilidad_anual": round(float(returns.std() * np.sqrt(252) * 100), 2),
    }

def normality_test(returns: pd.Series) -> dict:
    """
    Test de normalidad Shapiro-Wilk.
    p_value > 0.05 → distribución normal.
    """
    stat, p_value = stats.shapiro(returns.dropna().iloc[-200:])
    return {
        "statistic": round(float(stat), 4),
        "p_value":   round(float(p_value), 4),
        "es_normal": bool(p_value > 0.05),
    }

def stationarity_test(series: pd.Series) -> dict:
    """
    Test de estacionariedad Augmented Dickey-Fuller.
    p_value < 0.05 → serie estacionaria.
    """
    from statsmodels.tsa.stattools import adfuller
    result = adfuller(series.dropna())
    return {
        "adf_statistic": round(float(result[0]), 4),
        "p_value":       round(float(result[1]), 4),
        "es_estacionaria": bool(result[1] < 0.05),
        "critico_5pct":  round(float(result[4]["5%"]), 4),
    }

# ─── ANÁLISIS DE RIESGO ───────────────────────────────────────

def value_at_risk(returns: pd.Series,
                  confidence: float = 0.95,
                  capital: float = 10000.0) -> dict:
    """
    Value at Risk paramétrico y por simulación histórica.
    
    Responde: ¿cuánto puedo perder en el peor X% de los días?
    """
    # VaR paramétrico (asume normalidad)
    z_score  = stats.norm.ppf(1 - confidence)
    var_param = float(returns.mean() + z_score * returns.std())

    # VaR histórico (sin asumir normalidad)
    var_hist  = float(returns.quantile(1 - confidence))

    # CVaR / Expected Shortfall (pérdida promedio más allá del VaR)
    cvar = float(returns[returns <= var_hist].mean())

    return {
        "confidence":    f"{int(confidence*100)}%",
        "var_parametrico_pct":  round(var_param * 100, 3),
        "var_historico_pct":    round(var_hist  * 100, 3),
        "cvar_pct":             round(cvar      * 100, 3),
        "var_parametrico_usd":  round(abs(var_param) * capital, 2),
        "var_historico_usd":    round(abs(var_hist)  * capital, 2),
        "cvar_usd":             round(abs(cvar)      * capital, 2),
    }

def correlation_matrix(tickers_data: dict) -> pd.DataFrame:
    """
    Matriz de correlación entre múltiples activos.
    
    Args:
        tickers_data: dict {ticker: DataFrame OHLCV}
    """
    returns = pd.DataFrame({
        ticker: df["Close"].pct_change()
        for ticker, df in tickers_data.items()
    }).dropna()
    return returns.corr().round(4)

# ─── RETORNO ACUMULADO ────────────────────────────────────────

def cumulative_return(df: pd.DataFrame) -> pd.Series:
    """
    Retorno acumulado normalizado desde el inicio del período.
    Base 0% — permite comparar activos de distintos precios.
    """
    return (df["Close"] / df["Close"].iloc[0] - 1) * 100

def rolling_volatility(returns: pd.Series,
                        window: int = 21) -> pd.Series:
    """Volatilidad móvil anualizada (ventana de 21 días = 1 mes)."""
    return returns.rolling(window).std() * np.sqrt(252) * 100

def autocorrelation(returns: pd.Series, lags: int = 10) -> dict:
    """
    Autocorrelación de retornos para detectar patrones temporales.
    Valores cercanos a 0 → mercado eficiente.
    """
    acf_vals = [returns.autocorr(lag=i) for i in range(1, lags + 1)]
    return {f"lag_{i+1}": round(v, 4) for i, v in enumerate(acf_vals)}
