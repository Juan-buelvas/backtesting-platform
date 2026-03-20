from fpdf import FPDF
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.io as pio
import os
import tempfile
from datetime import datetime

class ReportePDF(FPDF):
    """Clase base del reporte con encabezado y pie de pagina."""

    def __init__(self, ticker: str, periodo: str):
        super().__init__()
        self.ticker  = ticker
        self.periodo = periodo
        self.set_auto_page_break(auto=True, margin=15)
        self.set_margins(15, 15, 15)

    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 8, f"Backtesting Platform  |  {self.ticker} - {self.periodo}", align="L")
        self.set_font("Helvetica", "", 9)
        self.cell(0, 8, f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}", align="R")
        self.ln(4)
        self.set_draw_color(220, 220, 220)
        self.line(15, self.get_y(), 195, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 8, f"Pagina {self.page_no()} | Juan Sebastian Buelvas Rodelo - Analista de Datos", align="C")

    def titulo_seccion(self, texto: str, color: tuple = (29, 158, 117)):
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(*color)
        self.ln(3)
        self.cell(0, 8, texto, ln=True)
        self.set_draw_color(*color)
        self.line(15, self.get_y(), 195, self.get_y())
        self.ln(4)
        self.set_text_color(0, 0, 0)

    def kpi_row(self, kpis: list):
        """
        Dibuja una fila de tarjetas KPI.
        kpis: lista de dicts con keys: label, value, color (opcional)
        """
        col_w = 175 / len(kpis)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(100, 100, 100)
        for kpi in kpis:
            self.set_fill_color(245, 245, 245)
            x = self.get_x()
            y = self.get_y()
            self.rect(x, y, col_w - 2, 16, "F")
            self.set_xy(x + 2, y + 2)
            self.cell(col_w - 6, 4, str(kpi["label"]), ln=True)
            color = kpi.get("color", (0, 0, 0))
            self.set_font("Helvetica", "B", 11)
            self.set_text_color(*color)
            self.set_xy(x + 2, y + 7)
            self.cell(col_w - 6, 6, str(kpi["value"]))
            self.set_xy(x + col_w, y)
            self.set_font("Helvetica", "", 8)
            self.set_text_color(100, 100, 100)
        self.ln(20)

    def texto_narrativo(self, texto: str):
        """Parrafo de texto justificado."""
        self.set_font("Helvetica", "", 10)
        self.set_text_color(50, 50, 50)
        self.multi_cell(0, 5, texto, align="J")
        self.ln(3)

    def insertar_grafica(self, fig, ancho: int = 175, alto: int = 80):
        """Exporta una figura Plotly a PNG y la inserta en el PDF."""
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            pio.write_image(fig, tmp.name, width=900, height=450, scale=1.5)
            self.image(tmp.name, x=15, w=ancho, h=alto)
        os.unlink(tmp.name)
        self.ln(4)


def generar_narrativa(metricas: dict, ticker: str) -> dict:
    """
    Genera textos narrativos automaticos basados en las metricas.
    Retorna dict con secciones de texto.
    """
    ret    = metricas.get("retorno_total", 0)
    bh     = metricas.get("benchmark_bh", 0)
    sharpe = metricas.get("sharpe", 0)
    mdd    = metricas.get("max_drawdown", 0)
    wr     = metricas.get("win_rate", 0)
    pf     = metricas.get("profit_factor", 0)

    # Calidad del retorno
    if ret > bh:
        perf = f"La estrategia supero al benchmark (Buy & Hold) en {round(ret - bh, 2)} puntos porcentuales, generando un retorno de {ret}% frente al {bh}% del mercado."
    elif ret > 0:
        perf = f"La estrategia genero un retorno positivo de {ret}%, aunque no logro superar al benchmark Buy & Hold ({bh}%). Esto sugiere que la gestion activa no anadio valor en este periodo."
    else:
        perf = f"La estrategia registro un retorno negativo de {ret}% en el periodo analizado, mientras que el benchmark Buy & Hold genero {bh}%. Se recomienda revisar los parametros de la estrategia."

    # Calidad del Sharpe
    if sharpe > 2:
        sharpe_txt = f"El Sharpe Ratio de {sharpe} es excelente (>2), indicando un retorno muy superior al riesgo asumido."
    elif sharpe > 1:
        sharpe_txt = f"El Sharpe Ratio de {sharpe} es bueno (>1), indicando una relacion riesgo-retorno favorable."
    elif sharpe > 0:
        sharpe_txt = f"El Sharpe Ratio de {sharpe} es positivo pero moderado. La estrategia genera retorno ajustado al riesgo, aunque con margen de mejora."
    else:
        sharpe_txt = f"El Sharpe Ratio de {sharpe} es negativo o nulo, indicando que la estrategia no compensa adecuadamente el riesgo asumido."

    # Drawdown
    if abs(mdd) < 5:
        dd_txt = f"El drawdown maximo de {mdd}% es muy controlado, indicando una estrategia de bajo riesgo."
    elif abs(mdd) < 15:
        dd_txt = f"El drawdown maximo de {mdd}% es moderado y aceptable para la mayoria de inversores."
    elif abs(mdd) < 25:
        dd_txt = f"El drawdown maximo de {mdd}% es significativo. El inversor debe estar preparado para tolerar caidas de esta magnitud sin cerrar la posicion."
    else:
        dd_txt = f"El drawdown maximo de {mdd}% es elevado. Se recomienda revisar el dimensionamiento de posiciones y los niveles de stop loss."

    # Conclusion general
    if sharpe > 1 and ret > 0 and abs(mdd) < 20:
        conclusion = f"En terminos generales, la estrategia aplicada sobre {ticker} presenta caracteristicas favorables para su implementacion. Se recomienda continuar monitoreando los parametros y ajustar el tamano de posicion segun las condiciones actuales del mercado."
    elif ret > 0:
        conclusion = f"La estrategia muestra potencial sobre {ticker} pero requiere optimizacion. Se sugiere ajustar los parametros de entrada y salida, y considerar filtros de tendencia adicionales para mejorar la relacion riesgo-retorno."
    else:
        conclusion = f"Los resultados sobre {ticker} no son favorables con los parametros actuales. Se recomienda explorar otras estrategias o activos, y considerar periodos de analisis mas extensos antes de implementar en cuenta real."

    return {
        "performance": perf,
        "sharpe":      sharpe_txt,
        "drawdown":    dd_txt,
        "conclusion":  conclusion,
    }


def semaforo_color(valor: float,
                   bueno: float,
                   malo: float,
                   invertido: bool = False) -> tuple:
    """Retorna color RGB segun umbral (verde/amarillo/rojo)."""
    if not invertido:
        if valor >= bueno:   return (29, 158, 117)   # verde
        elif valor >= malo:  return (186, 117, 23)   # amarillo
        else:                return (226, 75, 74)    # rojo
    else:
        if valor <= bueno:   return (29, 158, 117)
        elif valor <= malo:  return (186, 117, 23)
        else:                return (226, 75, 74)


def generar_reporte(
    ticker:   str,
    periodo:  str,
    df:       pd.DataFrame,
    metricas: dict,
    trades:   pd.DataFrame,
    equity:   pd.Series,
    returns:  pd.Series,
) -> bytes:
    """
    Genera el reporte PDF completo y retorna los bytes del archivo.
    """
    pdf      = ReportePDF(ticker, periodo)
    narrativa = generar_narrativa(metricas, ticker)

    # ── PORTADA ───────────────────────────────────────────────
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 24)
    pdf.set_text_color(29, 158, 117)
    pdf.ln(10)
    pdf.cell(0, 12, "Reporte de Analisis Financiero", ln=True, align="C")
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, ticker, ln=True, align="C")
    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 7, f"Periodo analizado: {periodo}  |  {len(df)} registros", ln=True, align="C")
    pdf.cell(0, 7, f"Rango: {str(df.index[0].date())} al {str(df.index[-1].date())}", ln=True, align="C")
    pdf.ln(8)

    # ── RESUMEN EJECUTIVO ─────────────────────────────────────
    pdf.titulo_seccion("1. Resumen ejecutivo")
    pdf.texto_narrativo(narrativa["performance"])
    pdf.texto_narrativo(narrativa["sharpe"])
    pdf.texto_narrativo(narrativa["drawdown"])

    # ── KPIs PRINCIPALES ──────────────────────────────────────
    pdf.titulo_seccion("2. Metricas de performance")
    pdf.kpi_row([
        {"label": "Retorno total",  "value": f"{metricas['retorno_total']}%",
         "color": semaforo_color(metricas["retorno_total"], 10, 0)},
        {"label": "Benchmark B&H", "value": f"{metricas['benchmark_bh']}%",
         "color": (100, 100, 100)},
        {"label": "Sharpe Ratio",  "value": str(metricas["sharpe"]),
         "color": semaforo_color(metricas["sharpe"], 1.5, 0.5)},
        {"label": "Max Drawdown",  "value": f"{metricas['max_drawdown']}%",
         "color": semaforo_color(metricas["max_drawdown"], -5, -20, invertido=True)},
    ])
    pdf.kpi_row([
        {"label": "Win Rate",       "value": f"{metricas['win_rate']}%",
         "color": semaforo_color(metricas["win_rate"], 55, 40)},
        {"label": "Profit Factor",  "value": str(metricas["profit_factor"]),
         "color": semaforo_color(metricas["profit_factor"], 1.5, 1.0)},
        {"label": "Total Trades",   "value": str(metricas["total_trades"]),
         "color": (0, 0, 0)},
        {"label": "Expectancy",     "value": f"${metricas['expectancy']}",
         "color": semaforo_color(metricas["expectancy"], 50, 0)},
    ])

    # ── CURVA DE EQUIDAD ──────────────────────────────────────
    pdf.titulo_seccion("3. Curva de equidad")
    bh_equity = metricas["capital_inicial"] * (df["Close"] / df["Close"].iloc[0])
    fig_eq = go.Figure()
    fig_eq.add_trace(go.Scatter(x=equity.index, y=equity.values,
        line=dict(color="#1D9E75", width=2), name="Estrategia"))
    fig_eq.add_trace(go.Scatter(x=bh_equity.index, y=bh_equity.values,
        line=dict(color="#888780", width=1.5, dash="dot"), name="Buy & Hold"))
    fig_eq.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(l=40, r=20, t=20, b=40),
        legend=dict(orientation="h", y=-0.2),
        yaxis_title="Capital ($)", height=400
    )
    pdf.insertar_grafica(fig_eq)

    # ── TABLA DE TRADES ───────────────────────────────────────
    pdf.titulo_seccion("4. Registro de operaciones")
    if len(trades) > 0:
        cols     = ["entry_date", "exit_date", "direction", "entry_price", "exit_price", "pnl", "exit_reason"]
        headers  = ["Entrada", "Salida", "Direccion", "P. Entrada", "P. Salida", "PnL ($)", "Razon"]
        col_ws   = [28, 28, 20, 25, 25, 22, 25]

        pdf.set_font("Helvetica", "B", 8)
        pdf.set_fill_color(29, 158, 117)
        pdf.set_text_color(255, 255, 255)
        for h, w in zip(headers, col_ws):
            pdf.cell(w, 6, h, border=0, fill=True)
        pdf.ln()

        pdf.set_font("Helvetica", "", 7.5)
        for _, row in trades[cols].iterrows():
            pdf.set_text_color(0, 0, 0)
            pdf.set_fill_color(250, 250, 250)
            vals = [
                str(row["entry_date"])[:10],
                str(row["exit_date"])[:10],
                str(row["direction"]),
                f"${row['entry_price']:.2f}",
                f"${row['exit_price']:.2f}",
                f"${row['pnl']:.2f}",
                str(row["exit_reason"]),
            ]
            pnl_val = row["pnl"]
            for i, (v, w) in enumerate(zip(vals, col_ws)):
                if i == 5:
                    pdf.set_text_color(29, 158, 117) if pnl_val > 0 else pdf.set_text_color(226, 75, 74)
                else:
                    pdf.set_text_color(0, 0, 0)
                pdf.cell(w, 5, v, border=0)
            pdf.ln()

    # ── CONCLUSIONES ──────────────────────────────────────────
    pdf.add_page()
    pdf.titulo_seccion("5. Conclusiones y recomendaciones")
    pdf.texto_narrativo(narrativa["conclusion"])
    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(29, 158, 117)
    pdf.cell(0, 6, "Nota legal:", ln=True)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(120, 120, 120)
    pdf.texto_narrativo(
        "Este reporte es generado automaticamente con fines educativos e informativos. "
        "Los resultados del backtesting son historicos y no garantizan rendimientos futuros. "
        "Este documento no constituye asesoramiento financiero. Consulte a un profesional antes de tomar decisiones de inversion."
    )

    return bytes(pdf.output())
