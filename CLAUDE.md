# backtesting-platform

## Descripción
Plataforma de análisis financiero cuantitativo y backtesting de estrategias de trading.

## Stack
- Python 3.13, Pandas, NumPy, SciPy
- yfinance para datos de mercado
- Plotly + Streamlit para visualización
- Prophet + Statsmodels para predicción
- FPDF2 para reportes PDF

## Estructura
- core/        → lógica de negocio pura (datos, indicadores, backtesting, riesgo)
- app/         → dashboard Streamlit multipage
- models/      → modelos predictivos (ARIMA, Prophet, Monte Carlo)
- reports/     → generación de PDFs
- tests/       → pruebas unitarias
- data/cache/  → caché local (ignorado por git)

## Estándares de código
- Código y variables en inglés
- Comentarios en español
- Type hints en todas las funciones
- Funciones puras y modulares
- Máximo 50 líneas por función

## Autor
Juan Sebastián Buelvas Rodelo
Analista de Datos — Universidad del Atlántico