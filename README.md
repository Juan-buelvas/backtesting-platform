# 📈 Backtesting Platform

Plataforma de análisis financiero cuantitativo y backtesting de estrategias de trading construida en Python. Analiza acciones, criptomonedas, divisas e índices con datos reales del mercado.

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.55-red)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

---

## Demo

> Dashboard interactivo con 5 páginas de análisis, 15 indicadores técnicos, modelos predictivos y generación de reportes PDF automáticos.

---

## Características

- **Datos en tiempo real** — descarga automática desde Yahoo Finance con caché local y auto-refresh configurable
- **15 indicadores técnicos** — SMA, EMA, MACD, RSI, Bollinger Bands, ATR, Stochastic, Williams %R, CCI, ADX, Parabolic SAR, OBV, VWAP, MFI, Ichimoku
- **Análisis estadístico** — VaR, CVaR, test de normalidad, test ADF, correlaciones, volatilidad móvil
- **Modelos predictivos** — ARIMA, Prophet (Meta) y simulación Monte Carlo (1000 escenarios)
- **Motor de backtesting** — simulación con spread, comisiones, slippage, lot-size dinámico ATR-based y 9 métricas de performance
- **Gestión de riesgo** — calculadora de posición, Kelly Criterion, frontera de Markowitz
- **Reportes PDF** — generación automática con narrativa inteligente, semáforos de métricas y gráficas embebidas

---

## Instalación
```bash
# 1. Clona el repositorio
git clone https://github.com/Juan-buelvas/backtesting-platform.git

# 2. Crea el entorno virtual
python -m venv venv --without-pip
venv\Scripts\Activate        # Windows
python -m ensurepip --upgrade

# 3. Instala dependencias
pip install -r requirements.txt

# 4. Ejecuta la aplicación
streamlit run app/main.py
```

---

## Estructura del proyecto
```
backtesting-platform/
├── app/
│   ├── main.py                 # Dashboard principal + sidebar
│   └── pages/
│       ├── 1_tecnico.py        # Análisis técnico (15 indicadores)
│       ├── 2_estadistica.py    # Análisis estadístico e inferencial
│       ├── 3_predictivo.py     # ARIMA, Prophet, Monte Carlo
│       ├── 4_backtesting.py    # Motor de backtesting + reporte PDF
│       └── 5_riesgo.py         # Gestión de riesgo y portafolio
├── core/
│   ├── data_loader.py          # Pipeline de descarga y caché
│   ├── data_cleaner.py         # Limpieza y validación de datos
│   ├── indicators.py           # Librería de indicadores técnicos
│   ├── backtester.py           # Motor de simulación de estrategias
│   ├── risk.py                 # Métricas de riesgo y performance
│   └── statistics.py          # Análisis estadístico avanzado
├── models/
│   ├── arima_model.py          # Modelo ARIMA con auto-orden
│   ├── prophet_model.py        # Modelo Prophet con estacionalidad
│   └── monte_carlo.py          # Simulación Monte Carlo GBM
├── reports/
│   └── pdf_generator.py        # Generador de reportes PDF
├── tests/
│   ├── test_data.py
│   ├── test_indicators.py
│   └── test_backtesting.py
├── data/cache/                 # Cache local (ignorado por git)
├── config.yaml                 # Parámetros globales del sistema
├── requirements.txt
└── CLAUDE.md
```

---

## Activos compatibles

| Categoría | Ejemplos |
|-----------|----------|
| Acciones | AAPL, TSLA, NVDA, MSFT, AMZN, GOOGL |
| Criptomonedas | BTC-USD, ETH-USD, SOL-USD |
| Forex | EURUSD=X, GBPUSD=X, USDCOP=X |
| Índices | SPY, QQQ, ^GSPC, ^DJI |

---

## Métricas de backtesting

| Métrica | Descripción |
|---------|-------------|
| Sharpe Ratio | Retorno ajustado por riesgo total |
| Sortino Ratio | Retorno ajustado por riesgo bajista |
| Max Drawdown | Mayor caída desde un pico |
| Win Rate | Porcentaje de operaciones ganadoras |
| Profit Factor | Ganancias totales / Pérdidas totales |
| Expectancy | Ganancia esperada por operación |
| Calmar Ratio | CAGR / Max Drawdown |

---

## Stack tecnológico

| Categoría | Tecnologías |
|-----------|-------------|
| Lenguaje | Python 3.13 |
| Dashboard | Streamlit, Plotly |
| Datos | yfinance, Pandas, NumPy |
| Estadística | SciPy, Statsmodels |
| Predicción | Prophet, ARIMA |
| Reportes | FPDF2, Kaleido |

---

## Autor

**Juan Sebastian Buelvas Rodelo**
Analista de Datos — Estudiante de Economia, Universidad del Atlantico


[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-blue)](https://www.linkedin.com/in/juan-sebastian-buelvas-70673633b)
[![GitHub](https://img.shields.io/badge/GitHub-Follow-black)](https://github.com/Juan-buelvas)
---

## Licencia

MIT License — libre para usar, modificar y distribuir con atribución.
