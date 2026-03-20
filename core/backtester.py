import pandas as pd
import numpy as np
import yaml
from core import indicators as ind
from core.risk import (
    calculate_lot_size, calculate_stop_loss, calculate_take_profit,
    apply_spread, calculate_commission, sharpe_ratio, sortino_ratio,
    max_drawdown, calmar_ratio, profit_factor, expectancy
)

def load_config() -> dict:
    with open("config.yaml", "r") as f:
        return yaml.safe_load(f)

def generate_signals(df: pd.DataFrame, strategy: str = "rsi_macd") -> pd.Series:
    """
    Genera señales de trading basadas en una estrategia.
    
    Retorna Serie con valores:
        1  = señal de compra (long)
       -1  = señal de venta (short)
        0  = sin señal
    """
    signals = pd.Series(0, index=df.index)

    if strategy == "rsi_macd":
        rsi     = ind.rsi(df["Close"])
        macd    = ind.macd(df["Close"])
        # Compra: RSI sale de sobreventa + cruce MACD alcista
        buy  = (rsi.shift(1) < 30) & (rsi > 30) & (macd["macd"] > macd["signal"])
        # Venta: RSI entra en sobrecompra + cruce MACD bajista
        sell = (rsi.shift(1) > 70) & (rsi < 70) & (macd["macd"] < macd["signal"])
        signals[buy]  =  1
        signals[sell] = -1

    elif strategy == "bollinger":
        bb    = ind.bollinger_bands(df["Close"])
        close = df["Close"]
        # Compra: precio toca banda inferior
        buy  = close < bb["bb_lower"]
        # Venta: precio toca banda superior
        sell = close > bb["bb_upper"]
        signals[buy]  =  1
        signals[sell] = -1

    elif strategy == "ema_cross":
        ema_fast = ind.ema(df["Close"], 9)
        ema_slow = ind.ema(df["Close"], 21)
        # Compra: cruce alcista EMA rápida sobre lenta
        buy  = (ema_fast.shift(1) < ema_slow.shift(1)) & (ema_fast > ema_slow)
        # Venta: cruce bajista EMA rápida bajo lenta
        sell = (ema_fast.shift(1) > ema_slow.shift(1)) & (ema_fast < ema_slow)
        signals[buy]  =  1
        signals[sell] = -1

    return signals

def run_backtest(df: pd.DataFrame,
                 strategy: str = "rsi_macd",
                 initial_capital: float = 10000.0) -> dict:
    """
    Ejecuta el backtesting de una estrategia sobre datos históricos.
    
    Args:
        df              : DataFrame OHLCV limpio
        strategy        : nombre de la estrategia a probar
        initial_capital : capital inicial en USD
    
    Returns:
        Diccionario con curva de equidad, trades y métricas
    """
    config     = load_config()
    spread     = config["broker"]["spread"]
    commission = config["broker"]["commission"]
    risk_pct   = config["risk"]["max_risk_per_trade"]
    sl_mult    = config["risk"]["atr_multiplier_sl"]
    tp_mult    = config["risk"]["atr_multiplier_tp"]

    signals    = generate_signals(df, strategy)
    atr_values = ind.atr(df)

    capital    = initial_capital
    position   = 0        # unidades en posición
    entry_price = 0.0
    stop_loss   = 0.0
    take_profit = 0.0
    direction   = 0

    trades     = []
    equity     = [capital]

    for i in range(1, len(df)):
        price     = float(df["Close"].iloc[i])
        atr_val   = float(atr_values.iloc[i]) if not pd.isna(atr_values.iloc[i]) else 0
        signal    = signals.iloc[i]
        date      = df.index[i]

        # Verifica si hay posición abierta
        if position != 0:
            hit_sl = (direction ==  1 and price <= stop_loss) or \
                     (direction == -1 and price >= stop_loss)
            hit_tp = (direction ==  1 and price >= take_profit) or \
                     (direction == -1 and price <= take_profit)

            if hit_sl or hit_tp or (signal != 0 and signal != direction):
                # Cierra posición
                exit_price  = price
                trade_value = abs(position) * exit_price
                comm        = calculate_commission(trade_value, commission)
                pnl         = direction * position * (exit_price - entry_price) - comm
                capital    += pnl

                trades.append({
                    "entry_date":  entry_date,
                    "exit_date":   date,
                    "direction":   "long" if direction == 1 else "short",
                    "entry_price": round(entry_price, 4),
                    "exit_price":  round(exit_price, 4),
                    "lot_size":    round(abs(position), 4),
                    "pnl":         round(pnl, 2),
                    "exit_reason": "SL" if hit_sl else ("TP" if hit_tp else "señal"),
                })
                position  = 0
                direction = 0

        # Abre nueva posición si hay señal y no hay posición abierta
        if position == 0 and signal != 0 and atr_val > 0:
            direction    = signal
            entry_price  = apply_spread(price, spread, direction)
            stop_loss    = calculate_stop_loss(entry_price, atr_val, direction, sl_mult)
            take_profit  = calculate_take_profit(entry_price, atr_val, direction, tp_mult)
            lot_size     = calculate_lot_size(capital, risk_pct, atr_val, entry_price, sl_mult)
            position     = lot_size * direction
            entry_date   = date

        equity.append(capital)

    # Cierra posición abierta al final del período
    if position != 0:
        exit_price  = float(df["Close"].iloc[-1])
        trade_value = abs(position) * exit_price
        comm        = calculate_commission(trade_value, commission)
        pnl         = direction * position * (exit_price - entry_price) - comm
        capital    += pnl
        trades.append({
            "entry_date":  entry_date,
            "exit_date":   df.index[-1],
            "direction":   "long" if direction == 1 else "short",
            "entry_price": round(entry_price, 4),
            "exit_price":  round(exit_price, 4),
            "lot_size":    round(abs(position), 4),
            "pnl":         round(pnl, 2),
            "exit_reason": "fin_período",
        })
        equity.append(capital)

    # Construye DataFrames de resultados
    trades_df  = pd.DataFrame(trades)
    equity_s   = pd.Series(equity[:len(df)], index=df.index)
    returns_s  = equity_s.pct_change().dropna()

    # Calcula métricas de benchmark (buy and hold)
    bh_return  = (df["Close"].iloc[-1] / df["Close"].iloc[0] - 1) * 100

    # Construye diccionario de métricas
    metricas = {
        "capital_inicial":  round(initial_capital, 2),
        "capital_final":    round(capital, 2),
        "retorno_total":    round((capital / initial_capital - 1) * 100, 2),
        "benchmark_bh":     round(bh_return, 2),
        "total_trades":     len(trades_df),
        "win_rate":         round(len(trades_df[trades_df["pnl"] > 0]) / len(trades_df) * 100, 2) if len(trades_df) > 0 else 0,
        "sharpe":           round(sharpe_ratio(returns_s), 2),
        "sortino":          round(sortino_ratio(returns_s), 2),
        "max_drawdown":     round(max_drawdown(equity_s) * 100, 2),
        "profit_factor":    profit_factor(trades_df) if len(trades_df) > 0 else 0,
        "expectancy":       expectancy(trades_df) if len(trades_df) > 0 else 0,
        "calmar":           round(calmar_ratio(returns_s, equity_s), 2),
    }

    return {
        "metricas": metricas,
        "trades":   trades_df,
        "equity":   equity_s,
        "returns":  returns_s,
    }
