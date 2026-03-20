from core.data_loader import download_data
from core.data_cleaner import clean_ohlcv, add_returns
from core.statistics import (
    descriptive_stats, normality_test, stationarity_test,
    value_at_risk, cumulative_return, autocorrelation
)
from models.arima_model import fit_arima
from models.prophet_model import fit_prophet
from models.monte_carlo import simulate_monte_carlo

df   = download_data("AAPL", "1Y")
df   = clean_ohlcv(df)
df   = add_returns(df)

print("=" * 45)
print(" ANÁLISIS ESTADÍSTICO — AAPL 1Y")
print("=" * 45)

# Descriptivo
desc = descriptive_stats(df["returns"])
print("\n--- Estadísticas descriptivas ---")
for k, v in desc.items():
    print(f"  {k:<25}: {v}")

# Normalidad
norm = normality_test(df["returns"])
print("\n--- Test de normalidad (Shapiro-Wilk) ---")
print(f"  p-value   : {norm['p_value']}")
print(f"  es_normal : {norm['es_normal']}")

# Estacionariedad
stat = stationarity_test(df["Close"])
print("\n--- Test de estacionariedad (ADF) ---")
print(f"  p-value          : {stat['p_value']}")
print(f"  es_estacionaria  : {stat['es_estacionaria']}")

# VaR
var = value_at_risk(df["returns"], confidence=0.95, capital=10000)
print("\n--- Value at Risk (95%) ---")
print(f"  VaR histórico    : {var['var_historico_pct']}%  (${var['var_historico_usd']})")
print(f"  CVaR             : {var['cvar_pct']}%  (${var['cvar_usd']})")

# Retorno acumulado
cum = cumulative_return(df)
print(f"\n--- Retorno acumulado 1Y ---")
print(f"  Inicio : 0.0%")
print(f"  Actual : {round(cum.iloc[-1], 2)}%")

# ARIMA
print("\n--- Pronóstico ARIMA (30 días) ---")
arima = fit_arima(df["Close"], forecast_days=30)
print(f"  Orden          : {arima['order']}")
print(f"  Precio actual  : ${arima['ultimo_precio']}")
print(f"  Forecast 30d   : ${arima['precio_forecast_30d']}")
print(f"  Cambio esperado: {arima['cambio_esperado_pct']}%")

# Prophet
print("\n--- Pronóstico Prophet (30 días) ---")
prophet = fit_prophet(df, forecast_days=30)
print(f"  Precio actual  : ${prophet['ultimo_precio']}")
print(f"  Forecast 30d   : ${prophet['precio_forecast']}")
print(f"  Tendencia      : {prophet['tendencia']}")
print(f"  Cambio esperado: {prophet['cambio_esperado_pct']}%")

# Monte Carlo
print("\n--- Simulación Monte Carlo (1000 escenarios, 252 días) ---")
mc = simulate_monte_carlo(df, days=252, simulations=1000)
print(f"  Precio actual  : ${mc['ultimo_precio']}")
print(f"  Precio mediano : ${mc['precio_mediano']}")
print(f"  Percentil 5%   : ${mc['percentil_5']}")
print(f"  Percentil 95%  : ${mc['percentil_95']}")
print(f"  Prob. ganancia : {mc['prob_ganancia']}%")
print(f"  Retorno esperado: {mc['retorno_esperado']}%")
