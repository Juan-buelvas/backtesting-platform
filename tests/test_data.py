from core.data_loader import download_data, get_ticker_info, PERIODS
from core.data_cleaner import clean_ohlcv, add_returns, get_summary

def test_multiple_tickers():
    """Prueba descarga y limpieza para distintos tipos de activos."""
    tickers = {
        "Acción":  "AAPL",
        "Cripto":  "BTC-USD",
        "Forex":   "EURUSD=X",
        "Índice":  "SPY",
    }

    for tipo, ticker in tickers.items():
        print(f"\n--- {tipo}: {ticker} ---")
        df = download_data(ticker, "1M")
        df = clean_ohlcv(df)
        df = add_returns(df)
        summary = get_summary(df, ticker)
        print(f"  Precio actual : ${summary['precio_actual']}")
        print(f"  Retorno 1M    : {summary['retorno_total']}%")
        print(f"  Volatilidad   : {summary['volatilidad']}%")
        info = get_ticker_info(ticker)
        print(f"  Nombre        : {info['name']}")

if __name__ == "__main__":
    test_multiple_tickers()
    