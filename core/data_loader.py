import yfinance as yf
import pandas as pd
import os
import yaml
from datetime import datetime, timedelta

# Carga la configuración global del proyecto
def load_config() -> dict:
    with open("config.yaml", "r") as f:
        return yaml.safe_load(f)

CONFIG = load_config()

# Períodos disponibles para el usuario
PERIODS = {
    "1D":  {"period": "1d",  "interval": "5m"},
    "1M":  {"period": "1mo", "interval": "1d"},
    "3M":  {"period": "3mo", "interval": "1d"},
    "6M":  {"period": "6mo", "interval": "1d"},
    "1Y":  {"period": "1y",  "interval": "1d"},
    "3Y":  {"period": "3y",  "interval": "1wk"},
    "5Y":  {"period": "5y",  "interval": "1wk"},
}

def get_cache_path(ticker: str, period: str) -> str:
    """Devuelve la ruta del archivo de caché para un ticker y período."""
    cache_dir = CONFIG["data"]["cache_dir"]
    os.makedirs(cache_dir, exist_ok=True)
    return os.path.join(cache_dir, f"{ticker}_{period}.csv")

def is_cache_valid(cache_path: str) -> bool:
    """Verifica si el caché existe y no ha expirado."""
    if not os.path.exists(cache_path):
        return False
    expiry_minutes = CONFIG["data"]["cache_expiry_minutes"]
    file_time = datetime.fromtimestamp(os.path.getmtime(cache_path))
    return datetime.now() - file_time < timedelta(minutes=expiry_minutes)

def download_data(ticker: str, period: str = "1Y", force_refresh: bool = False) -> pd.DataFrame:
    """
    Descarga datos históricos OHLCV de un activo.
    Usa caché local para evitar descargas repetidas.
    
    Args:
        ticker: Símbolo del activo (ej: 'AAPL', 'BTC-USD', 'EURUSD=X')
        period: Período de tiempo ('1D','1M','3M','6M','1Y','3Y','5Y')
        force_refresh: Si True, ignora el caché y descarga de nuevo
    
    Returns:
        DataFrame con columnas: Open, High, Low, Close, Volume
    """
    cache_path = get_cache_path(ticker, period)

    # Usa caché si es válido y no se fuerza actualización
    if not force_refresh and is_cache_valid(cache_path):
        print(f"[caché] Cargando {ticker} ({period}) desde disco...")
        df = pd.read_csv(cache_path, index_col=0, parse_dates=True)
        return df

    # Descarga desde Yahoo Finance
    print(f"[descarga] Obteniendo {ticker} ({period}) desde Yahoo Finance...")
    params = PERIODS.get(period, PERIODS["1Y"])
    
    df = yf.download(
        tickers=ticker,
        period=params["period"],
        interval=params["interval"],
        auto_adjust=True,
        progress=False
    )

    if df.empty:
        raise ValueError(f"No se encontraron datos para el ticker '{ticker}'. Verifica que sea válido.")

    # Limpieza básica
    df.columns = [col[0] if isinstance(col, tuple) else col for col in df.columns]
    df = df[["Open", "High", "Low", "Close", "Volume"]]
    df = df.dropna()
    df.index.name = "Date"

    # Guarda en caché
    df.to_csv(cache_path)
    print(f"[ok] {len(df)} registros guardados para {ticker} ({period})")

    return df

def get_ticker_info(ticker: str) -> dict:
    """Obtiene información básica del activo: nombre, sector, moneda."""
    try:
        info = yf.Ticker(ticker).info
        return {
            "name":     info.get("longName", ticker),
            "sector":   info.get("sector", "N/A"),
            "currency": info.get("currency", "USD"),
            "exchange": info.get("exchange", "N/A"),
        }
    except Exception:
        return {"name": ticker, "sector": "N/A", "currency": "USD", "exchange": "N/A"}
    