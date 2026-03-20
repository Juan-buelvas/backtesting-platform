import pandas as pd
import numpy as np

# ─── TENDENCIA ────────────────────────────────────────────────

def sma(series: pd.Series, period: int) -> pd.Series:
    """Media móvil simple."""
    return series.rolling(window=period).mean()

def ema(series: pd.Series, period: int) -> pd.Series:
    """Media móvil exponencial."""
    return series.ewm(span=period, adjust=False).mean()

def macd(series: pd.Series,
         fast: int = 12,
         slow: int = 26,
         signal: int = 9) -> pd.DataFrame:
    """
    MACD: línea, señal e histograma.
    Retorna DataFrame con columnas: macd, signal, histogram.
    """
    ema_fast   = ema(series, fast)
    ema_slow   = ema(series, slow)
    macd_line  = ema_fast - ema_slow
    signal_line = ema(macd_line, signal)
    histogram  = macd_line - signal_line

    return pd.DataFrame({
        "macd":      macd_line,
        "signal":    signal_line,
        "histogram": histogram,
    })

def adx(df: pd.DataFrame, period: int = 14) -> pd.Series:
    """
    Average Directional Index — mide la fuerza de la tendencia.
    Valores > 25 indican tendencia fuerte.
    """
    high  = df["High"]
    low   = df["Low"]
    close = df["Close"]

    plus_dm  = high.diff()
    minus_dm = low.diff().abs()
    plus_dm[plus_dm < 0]   = 0
    minus_dm[minus_dm < 0] = 0

    tr = pd.concat([
        high - low,
        (high - close.shift()).abs(),
        (low  - close.shift()).abs()
    ], axis=1).max(axis=1)

    atr_val    = tr.rolling(period).mean()
    plus_di    = 100 * (plus_dm.rolling(period).mean()  / atr_val)
    minus_di   = 100 * (minus_dm.rolling(period).mean() / atr_val)
    dx         = (abs(plus_di - minus_di) / (plus_di + minus_di)) * 100
    return dx.rolling(period).mean()

def parabolic_sar(df: pd.DataFrame,
                  step: float = 0.02,
                  max_step: float = 0.2) -> pd.Series:
    """Parabolic SAR — identifica reversiones de tendencia."""
    high  = df["High"].values
    low   = df["Low"].values
    close = df["Close"].values
    n     = len(close)

    sar    = np.zeros(n)
    trend  = np.zeros(n)   # 1 = alcista, -1 = bajista
    ep     = np.zeros(n)   # extreme point
    af     = np.zeros(n)   # acceleration factor

    sar[0]   = low[0]
    trend[0] = 1
    ep[0]    = high[0]
    af[0]    = step

    for i in range(1, n):
        if trend[i-1] == 1:
            sar[i] = sar[i-1] + af[i-1] * (ep[i-1] - sar[i-1])
            sar[i] = min(sar[i], low[i-1], low[i-2] if i > 1 else low[i-1])
            if low[i] < sar[i]:
                trend[i] = -1
                sar[i]   = ep[i-1]
                ep[i]    = low[i]
                af[i]    = step
            else:
                trend[i] = 1
                ep[i]    = max(ep[i-1], high[i])
                af[i]    = min(af[i-1] + step, max_step) if ep[i] > ep[i-1] else af[i-1]
        else:
            sar[i] = sar[i-1] + af[i-1] * (ep[i-1] - sar[i-1])
            sar[i] = max(sar[i], high[i-1], high[i-2] if i > 1 else high[i-1])
            if high[i] > sar[i]:
                trend[i] = 1
                sar[i]   = ep[i-1]
                ep[i]    = high[i]
                af[i]    = step
            else:
                trend[i] = -1
                ep[i]    = min(ep[i-1], low[i])
                af[i]    = min(af[i-1] + step, max_step) if ep[i] < ep[i-1] else af[i-1]

    return pd.Series(sar, index=df.index, name="sar")

# ─── MOMENTUM ─────────────────────────────────────────

def rsi(series: pd.Series, period: int = 14) -> pd.Series:
    """
    Relative Strength Index.
    Sobrecompra > 70, sobreventa < 30.
    """
    delta = series.diff()
    gain  = delta.clip(lower=0).rolling(period).mean()
    loss  = (-delta.clip(upper=0)).rolling(period).mean()
    rs    = gain / loss
    return 100 - (100 / (1 + rs))

def stochastic(df: pd.DataFrame,
               k_period: int = 14,
               d_period: int = 3) -> pd.DataFrame:
    """
    Oscilador estocástico %K y %D.
    Sobrecompra > 80, sobreventa < 20.
    """
    low_min  = df["Low"].rolling(k_period).min()
    high_max = df["High"].rolling(k_period).max()
    k = 100 * (df["Close"] - low_min) / (high_max - low_min)
    d = k.rolling(d_period).mean()
    return pd.DataFrame({"stoch_k": k, "stoch_d": d})

def williams_r(df: pd.DataFrame, period: int = 14) -> pd.Series:
    """
    Williams %R — oscilador de momentum inverso.
    Sobrecompra > -20, sobreventa < -80.
    """
    high_max = df["High"].rolling(period).max()
    low_min  = df["Low"].rolling(period).min()
    return -100 * (high_max - df["Close"]) / (high_max - low_min)

def cci(df: pd.DataFrame, period: int = 20) -> pd.Series:
    """
    Commodity Channel Index.
    Sobrecompra > 100, sobreventa < -100.
    """
    typical_price = (df["High"] + df["Low"] + df["Close"]) / 3
    sma_tp = typical_price.rolling(period).mean()
    mad    = typical_price.rolling(period).apply(
                 lambda x: np.abs(x - x.mean()).mean()
             )
    return (typical_price - sma_tp) / (0.015 * mad)

# ─── VOLATILIDAD ──────────────────────────────────────────────

def bollinger_bands(series: pd.Series,
                    period: int = 20,
                    std_dev: float = 2.0) -> pd.DataFrame:
    """Bandas de Bollinger: banda superior, media y banda inferior."""
    mid   = sma(series, period)
    std   = series.rolling(period).std()
    upper = mid + std_dev * std
    lower = mid - std_dev * std
    return pd.DataFrame({
        "bb_upper": upper,
        "bb_mid":   mid,
        "bb_lower": lower,
    })

def atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    """
    Average True Range — mide la volatilidad real del activo.
    Clave para calcular tamaño de posición.
    """
    high  = df["High"]
    low   = df["Low"]
    close = df["Close"]
    tr = pd.concat([
        high - low,
        (high - close.shift()).abs(),
        (low  - close.shift()).abs()
    ], axis=1).max(axis=1)
    return tr.rolling(period).mean()

# ─── VOLUMEN ──────────────────────────────────────────────────

def obv(df: pd.DataFrame) -> pd.Series:
    """On-Balance Volume — confirma tendencias con volumen."""
    direction = np.sign(df["Close"].diff())
    return (direction * df["Volume"]).fillna(0).cumsum()

def vwap(df: pd.DataFrame) -> pd.Series:
    """
    Volume Weighted Average Price.
    Precio promedio ponderado por volumen — referencia institucional.
    """
    typical = (df["High"] + df["Low"] + df["Close"]) / 3
    return (typical * df["Volume"]).cumsum() / df["Volume"].cumsum()

def mfi(df: pd.DataFrame, period: int = 14) -> pd.Series:
    """
    Money Flow Index — RSI ponderado por volumen.
    Sobrecompra > 80, sobreventa < 20.
    """
    typical  = (df["High"] + df["Low"] + df["Close"]) / 3
    raw_mf   = typical * df["Volume"]
    pos_mf   = raw_mf.where(typical > typical.shift(1), 0)
    neg_mf   = raw_mf.where(typical < typical.shift(1), 0)
    mf_ratio = pos_mf.rolling(period).sum() / neg_mf.rolling(period).sum()
    return 100 - (100 / (1 + mf_ratio))

