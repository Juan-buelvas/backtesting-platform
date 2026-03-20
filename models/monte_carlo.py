import pandas as pd
import numpy as np

def simulate_monte_carlo(df: pd.DataFrame,
                          days: int = 252,
                          simulations: int = 1000,
                          confidence: float = 0.95) -> dict:
    """
    Simulación Monte Carlo de trayectorias de precio.
    
    Usa movimiento browniano geométrico (GBM) —
    el modelo estándar en finanzas cuantitativas.
    
    Args:
        df          : DataFrame OHLCV
        days        : días a simular hacia adelante
        simulations : número de trayectorias (1000 por defecto)
        confidence  : nivel de confianza para bandas
    """
    returns     = df["Close"].pct_change().dropna()
    mu          = returns.mean()       # retorno promedio diario
    sigma       = returns.std()        # volatilidad diaria
    last_price  = float(df["Close"].iloc[-1])

    # Genera matriz de retornos aleatorios
    np.random.seed(42)
    random_returns = np.random.normal(
        loc=mu,
        scale=sigma,
        size=(days, simulations)
    )

    # Construye trayectorias de precio
    price_paths = np.zeros((days + 1, simulations))
    price_paths[0] = last_price

    for t in range(1, days + 1):
        price_paths[t] = price_paths[t-1] * (1 + random_returns[t-1])

    # Precios finales de todas las simulaciones
    final_prices = price_paths[-1]

    # Bandas de confianza
    lower_pct = (1 - confidence) / 2
    upper_pct = 1 - lower_pct

    return {
        "ultimo_precio":    round(last_price, 2),
        "precio_mediano":   round(float(np.median(final_prices)), 2),
        "precio_medio":     round(float(np.mean(final_prices)), 2),
        "percentil_5":      round(float(np.percentile(final_prices, 5)), 2),
        "percentil_95":     round(float(np.percentile(final_prices, 95)), 2),
        "prob_ganancia":    round(float(np.mean(final_prices > last_price) * 100), 2),
        "retorno_esperado": round(float((np.mean(final_prices) / last_price - 1) * 100), 2),
        "price_paths":      price_paths,
        "simulations":      simulations,
        "days":             days,
    }
