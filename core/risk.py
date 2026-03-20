import pandas as pd
import numpy as np

def calculate_lot_size(capital: float,
                       risk_pct: float,
                       atr_value: float,
                       price: float,
                       atr_multiplier: float = 1.5) -> float:
    """
    Calcula el tamaño de posición basado en ATR y % de riesgo.
    
    Args:
        capital       : capital disponible en cuenta
        risk_pct      : porcentaje máximo a arriesgar por trade (ej: 0.02 = 2%)
        atr_value     : valor del ATR en el momento de entrada
        price         : precio de entrada
        atr_multiplier: múltiplo de ATR para el stop loss
    
    Returns:
        Número de unidades/acciones a comprar
    """
    riesgo_dinero = capital * risk_pct
    stop_distance = atr_value * atr_multiplier
    if stop_distance == 0:
        return 0
    lot_size = riesgo_dinero / stop_distance
    return round(lot_size, 4)

def calculate_stop_loss(entry_price: float,
                        atr_value: float,
                        direction: int,
                        multiplier: float = 1.5) -> float:
    """
    Calcula el stop loss basado en ATR.
    
    Args:
        direction: 1 para long, -1 para short
    """
    return entry_price - direction * atr_value * multiplier

def calculate_take_profit(entry_price: float,
                          atr_value: float,
                          direction: int,
                          multiplier: float = 3.0) -> float:
    """
    Calcula el take profit basado en ATR.
    Risk/Reward por defecto: 1:2 (sl=1.5x, tp=3x)
    """
    return entry_price + direction * atr_value * multiplier

def apply_spread(price: float,
                 spread: float,
                 direction: int) -> float:
    """
    Aplica el spread del broker al precio de entrada.
    En long: precio sube. En short: precio baja.
    """
    return price + direction * price * spread

def calculate_commission(trade_value: float,
                         commission_rate: float) -> float:
    """Calcula la comisión por operación."""
    return trade_value * commission_rate

def sharpe_ratio(returns: pd.Series,
                 risk_free_rate: float = 0.02) -> float:
    """
    Sharpe Ratio anualizado.
    > 1.0 bueno, > 2.0 excelente.
    """
    excess = returns - risk_free_rate / 252
    if returns.std() == 0:
        return 0.0
    return float(np.sqrt(252) * excess.mean() / returns.std())

def sortino_ratio(returns: pd.Series,
                  risk_free_rate: float = 0.02) -> float:
    """
    Sortino Ratio — solo penaliza la volatilidad negativa.
    Más justo que el Sharpe para estrategias asimétricas.
    """
    excess     = returns - risk_free_rate / 252
    downside   = returns[returns < 0].std()
    if downside == 0:
        return 0.0
    return float(np.sqrt(252) * excess.mean() / downside)

def max_drawdown(equity_curve: pd.Series) -> float:
    """
    Maximum Drawdown — mayor caída desde un pico.
    Retorna valor negativo (ej: -0.25 = -25%).
    """
    peak    = equity_curve.cummax()
    drawdown = (equity_curve - peak) / peak
    return float(drawdown.min())

def calmar_ratio(returns: pd.Series,
                 equity_curve: pd.Series) -> float:
    """
    Calmar Ratio = CAGR / |Max Drawdown|.
    Mide retorno anualizado relativo al peor drawdown.
    """
    cagr = (1 + returns).prod() ** (252 / len(returns)) - 1
    mdd  = abs(max_drawdown(equity_curve))
    if mdd == 0:
        return 0.0
    return float(cagr / mdd)

def profit_factor(trades: pd.DataFrame) -> float:
    """
    Profit Factor = suma ganancias / suma pérdidas.
    > 1.5 aceptable, > 2.0 bueno.
    """
    ganadores = trades[trades["pnl"] > 0]["pnl"].sum()
    perdedores = abs(trades[trades["pnl"] < 0]["pnl"].sum())
    if perdedores == 0:
        return float("inf")
    return round(float(ganadores / perdedores), 2)

def expectancy(trades: pd.DataFrame) -> float:
    """
    Expectancy = (win_rate * avg_win) - (loss_rate * avg_loss).
    Ganancia esperada promedio por operación.
    """
    wins   = trades[trades["pnl"] > 0]["pnl"]
    losses = trades[trades["pnl"] < 0]["pnl"]
    win_rate  = len(wins) / len(trades) if len(trades) > 0 else 0
    loss_rate = 1 - win_rate
    avg_win   = wins.mean()  if len(wins)   > 0 else 0
    avg_loss  = abs(losses.mean()) if len(losses) > 0 else 0
    return round(float(win_rate * avg_win - loss_rate * avg_loss), 4)
