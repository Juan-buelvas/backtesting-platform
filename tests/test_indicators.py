from core.data_loader import download_data
from core.data_cleaner import clean_ohlcv
from core import indicators as ind

df = download_data("AAPL", "3M")
df = clean_ohlcv(df)

macd = ind.macd(df["Close"])
bb   = ind.bollinger_bands(df["Close"])
sto  = ind.stochastic(df)

precio = df["Close"].iloc[-1]

print("--- Indicadores AAPL (último día) ---")
print(f"Precio     : {precio:.2f}")
print(f"SMA 20     : {ind.sma(df['Close'], 20).iloc[-1]:.2f}")
print(f"EMA 20     : {ind.ema(df['Close'], 20).iloc[-1]:.2f}")
print(f"RSI 14     : {ind.rsi(df['Close']).iloc[-1]:.2f}")
print(f"ATR 14     : {ind.atr(df).iloc[-1]:.2f}")
print(f"MACD       : {macd['macd'].iloc[-1]:.2f}")
print(f"Señal MACD : {macd['signal'].iloc[-1]:.2f}")
print(f"BB Upper   : {bb['bb_upper'].iloc[-1]:.2f}")
print(f"BB Lower   : {bb['bb_lower'].iloc[-1]:.2f}")
print(f"Stoch K    : {sto['stoch_k'].iloc[-1]:.2f}")
print(f"Williams R : {ind.williams_r(df).iloc[-1]:.2f}")
print(f"CCI        : {ind.cci(df).iloc[-1]:.2f}")
print(f"MFI        : {ind.mfi(df).iloc[-1]:.2f}")
print(f"OBV        : {ind.obv(df).iloc[-1]:,.0f}")
print(f"VWAP       : {ind.vwap(df).iloc[-1]:.2f}")
print(f"ADX        : {ind.adx(df).iloc[-1]:.2f}")
print(f"SAR        : {ind.parabolic_sar(df).iloc[-1]:.2f}")
