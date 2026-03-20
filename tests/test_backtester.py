from core.data_loader import download_data
from core.data_cleaner import clean_ohlcv, add_returns
from core.backtester import run_backtest

df = download_data("AAPL", "1Y")
df = clean_ohlcv(df)

estrategias = ["rsi_macd", "bollinger", "ema_cross"]

for estrategia in estrategias:
    print(f"\n{'='*45}")
    print(f" Estrategia: {estrategia.upper()}")
    print(f"{'='*45}")
    resultado = run_backtest(df, strategy=estrategia, initial_capital=10000)
    m = resultado["metricas"]
    t = resultado["trades"]
    print(f" Capital inicial : ${m['capital_inicial']:,.2f}")
    print(f" Capital final   : ${m['capital_final']:,.2f}")
    print(f" Retorno total   : {m['retorno_total']}%")
    print(f" Benchmark B&H   : {m['benchmark_bh']}%")
    print(f" Total trades    : {m['total_trades']}")
    print(f" Win rate        : {m['win_rate']}%")
    print(f" Sharpe Ratio    : {m['sharpe']}")
    print(f" Sortino Ratio   : {m['sortino']}")
    print(f" Max Drawdown    : {m['max_drawdown']}%")
    print(f" Profit Factor   : {m['profit_factor']}")
    print(f" Expectancy      : ${m['expectancy']}")
    print(f" Calmar Ratio    : {m['calmar']}")
    if len(t) > 0:
        print(f"\n Últimos 3 trades:")
        print(t[["entry_date","exit_date","direction","pnl","exit_reason"]].tail(3).to_string(index=False))
        
        