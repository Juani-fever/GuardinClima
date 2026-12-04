"""Genera el Excel con historial, tablas resumen y los 3 gráficos solicitados.

Uso:
    python scripts/generar_excel_graficos.py
    python scripts/generar_excel_graficos.py --ciudad "Buenos Aires"
"""

import argparse
import sys
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
if str(RAIZ_PROYECTO) not in sys.path:
    sys.path.insert(0, str(RAIZ_PROYECTO))

from src.analytics import calcular_estadisticas_globales, obtener_serie_temporal_ciudad
from src.config import EXCEL_GRAFICOS_PATH, HISTORIAL_CSV
from src.storage import leer_historial

_FILL_HEADER = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
_FONT_HEADER = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
_FONT_TITULO = Font(name="Calibri", size=12, bold=True, color="1F4E78")
_FONT_NORMAL = Font(name="Calibri", size=10)
_BORDE = Border(
    left=Side(style="thin", color="CCCCCC"),
    right=Side(style="thin", color="CCCCCC"),
    top=Side(style="thin", color="CCCCCC"),
    bottom=Side(style="thin", color="CCCCCC"),
)


def _parsear_fecha(fecha_texto):
    limpio = (fecha_texto or "").strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(limpio, fmt)
        except ValueError:
            continue
    return limpio


def _ajustar_anchos(ws):
    for col in ws.columns:
        letra = get_column_letter(col[0].column)
        largo = max((len(str(c.value or "")) for c in col), default=10)
        ws.column_dimensions[letra].width = max(12, min(largo + 4, 34))


def _estilizar_cabecera(ws, fila, col_fin):
    for col in range(1, col_fin + 1):
        celda = ws.cell(row=fila, column=col)
        celda.fill = _FILL_HEADER
        celda.font = _FONT_HEADER
        celda.alignment = Alignment(horizontal="center")
        celda.border = _BORDE


def generar_excel_desde_csv(
    ruta_csv=HISTORIAL_CSV,
    ruta_salida=EXCEL_GRAFICOS_PATH,
    ciudad_lineas=None,
):
    historial = leer_historial(ruta=ruta_csv)
    if not historial:
        return False, f"'{ruta_csv}' no tiene registros para generar el Excel."

    stats = calcular_estadisticas_globales(historial)
    if ciudad_lineas:
        ciudad_serie, serie_temporal = obtener_serie_temporal_ciudad(historial, ciudad_lineas)
        if not serie_temporal:
            return False, f"No hay registros de '{ciudad_lineas}' en {ruta_csv.name}."
    else:
        ciudad_serie = stats["ciudad_serie_principal"]
        serie_temporal = stats["serie_temporal_ciudad"]

    wb = Workbook()

    # Hoja 1: Historial Global
    ws_hist = wb.active
    ws_hist.title = "Historial_Global"
    encabezados = [
        "NombreDeUsuario",
        "Ciudad",
        "Fecha_Hora",
        "Temperatura_C",
        "Condicion_Clima",
        "Humedad_Porcentaje",
        "Viento_kmh",
    ]
    for col_idx, titulo in enumerate(encabezados, start=1):
        ws_hist.cell(row=1, column=col_idx, value=titulo)
    _estilizar_cabecera(ws_hist, 1, 7)

    for idx, reg in enumerate(sorted(historial, key=lambda r: str(r["Fecha_Hora"])), start=2):
        fecha_dt = _parsear_fecha(reg["Fecha_Hora"])
        valores = [
            reg["NombreDeUsuario"],
            reg["Ciudad"],
            fecha_dt,
            float(reg["Temperatura_C"]),
            reg["Condicion_Clima"],
            float(reg["Humedad_Porcentaje"]),
            float(reg["Viento_kmh"]),
        ]
        for col_idx, val in enumerate(valores, start=1):
            celda = ws_hist.cell(row=idx, column=col_idx, value=val)
            celda.font = _FONT_NORMAL
            celda.border = _BORDE
            if col_idx == 3 and isinstance(val, datetime):
                celda.number_format = "yyyy-mm-dd hh:mm"
            elif col_idx in (4, 6, 7):
                celda.number_format = "0.0"

    ws_hist.auto_filter.ref = f"A1:G{ws_hist.max_row}"
    _ajustar_anchos(ws_hist)

    # Hoja 2: Tablas Resumen
    ws_res = wb.create_sheet(title="Tablas_Resumen")
    ws_res["A1"] = "Resumen General"
    ws_res["A1"].font = _FONT_TITULO

    kpis = [
        ("Número total de consultas", int(stats["total_consultas"]), "0"),
        ("Ciudad más consultada", ", ".join(stats["ciudades_mas_consultadas"]), "@"),
        ("Temperatura promedio (°C)", float(stats["temperatura_promedio"]), "0.0"),
        ("Humedad promedio (%)", float(stats["humedad_promedio"]), "0.0"),
        ("Viento promedio (km/h)", float(stats["viento_promedio"]), "0.0"),
    ]
    ws_res.cell(row=2, column=1, value="Indicador")
    ws_res.cell(row=2, column=2, value="Valor")
    _estilizar_cabecera(ws_res, 2, 2)

    fila = 3
    for nombre, val, fmt in kpis:
        c1 = ws_res.cell(row=fila, column=1, value=nombre)
        c2 = ws_res.cell(row=fila, column=2, value=val)
        c1.border = c2.border = _BORDE
        c2.number_format = fmt
        fila += 1

    # Tabla 1: Consultas por ciudad
    fila += 1
    ws_res.cell(row=fila, column=1, value="Consultas por ciudad").font = _FONT_TITULO
    fila += 1
    t1_header = fila
    ws_res.cell(row=t1_header, column=1, value="Ciudad")
    ws_res.cell(row=t1_header, column=2, value="Consultas")
    ws_res.cell(row=t1_header, column=3, value="Porcentaje")
    _estilizar_cabecera(ws_res, t1_header, 3)

    t1_inicio = t1_header + 1
    fila = t1_inicio
    for item in stats["consultas_por_ciudad"]:
        c1 = ws_res.cell(row=fila, column=1, value=item["ciudad"])
        c2 = ws_res.cell(row=fila, column=2, value=int(item["consultas"]))
        c3 = ws_res.cell(row=fila, column=3, value=round(item["porcentaje"] / 100.0, 4))
        c1.border = c2.border = c3.border = _BORDE
        c2.number_format = "0"
        c3.number_format = "0.0%"
        fila += 1
    t1_fin = fila - 1

    # Tabla 2: Evolución de temperatura
    fila += 1
    ws_res.cell(row=fila, column=1, value=f"Evolución de temperatura - {ciudad_serie}").font = _FONT_TITULO
    fila += 1
    t2_header = fila
    ws_res.cell(row=t2_header, column=1, value="Fecha y Hora")
    ws_res.cell(row=t2_header, column=2, value="Temperatura (°C)")
    _estilizar_cabecera(ws_res, t2_header, 2)

    t2_inicio = t2_header + 1
    fila = t2_inicio
    for punto in serie_temporal:
        fecha_dt = _parsear_fecha(punto["fecha_hora"])
        c1 = ws_res.cell(row=fila, column=1, value=fecha_dt)
        c2 = ws_res.cell(row=fila, column=2, value=float(punto["temperatura_c"]))
        c1.border = c2.border = _BORDE
        if isinstance(fecha_dt, datetime):
            c1.number_format = "dd/mm hh:mm"
        c2.number_format = "0.0"
        fila += 1
    t2_fin = fila - 1

    # Tabla 3: Distribución de condiciones
    fila += 1
    ws_res.cell(row=fila, column=1, value="Condiciones climáticas").font = _FONT_TITULO
    fila += 1
    t3_header = fila
    ws_res.cell(row=t3_header, column=1, value="Condición")
    ws_res.cell(row=t3_header, column=2, value="Cantidad")
    ws_res.cell(row=t3_header, column=3, value="Porcentaje")
    _estilizar_cabecera(ws_res, t3_header, 3)

    t3_inicio = t3_header + 1
    fila = t3_inicio
    for item in stats["distribucion_condiciones"]:
        c1 = ws_res.cell(row=fila, column=1, value=item["condicion"])
        c2 = ws_res.cell(row=fila, column=2, value=int(item["cantidad"]))
        c3 = ws_res.cell(row=fila, column=3, value=round(item["porcentaje"] / 100.0, 4))
        c1.border = c2.border = c3.border = _BORDE
        c2.number_format = "0"
        c3.number_format = "0.0%"
        fila += 1
    t3_fin = fila - 1

    _ajustar_anchos(ws_res)

    # Hoja 3: Gráficos
    ws_graf = wb.create_sheet(title="Graficos")
    ws_graf["B1"] = "Gráficos - GuardianClima ITBA"
    ws_graf["B1"].font = _FONT_TITULO

    g_barras = BarChart()
    g_barras.type = "col"
    g_barras.title = "Consultas por ciudad"
    g_barras.y_axis.title = "Consultas"
    g_barras.x_axis.title = "Ciudad"
    g_barras.legend = None
    g_barras.width = 15
    g_barras.height = 10
    g_barras.dataLabels = DataLabelList()
    g_barras.dataLabels.showVal = True
    g_barras.dataLabels.showCatName = False
    g_barras.dataLabels.showSerName = False
    g_barras.add_data(Reference(ws_res, min_col=2, min_row=t1_header, max_row=t1_fin), titles_from_data=True)
    g_barras.set_categories(Reference(ws_res, min_col=1, min_row=t1_inicio, max_row=t1_fin))
    ws_graf.add_chart(g_barras, "B3")

    g_lineas = LineChart()
    g_lineas.title = f"Evolución de temperatura en {ciudad_serie} (°C)"
    g_lineas.y_axis.title = "Temperatura (°C)"
    g_lineas.x_axis.title = "Fecha y hora"
    g_lineas.legend = None
    g_lineas.width = 15
    g_lineas.height = 10
    g_lineas.add_data(Reference(ws_res, min_col=2, min_row=t2_header, max_row=t2_fin), titles_from_data=True)
    g_lineas.set_categories(Reference(ws_res, min_col=1, min_row=t2_inicio, max_row=t2_fin))
    if g_lineas.series:
        g_lineas.series[0].marker.symbol = "circle"
    ws_graf.add_chart(g_lineas, "K3")

    g_torta = PieChart()
    g_torta.title = "Distribución porcentual de condiciones climáticas"
    g_torta.width = 16
    g_torta.height = 11
    g_torta.legend.position = "b"
    g_torta.add_data(Reference(ws_res, min_col=2, min_row=t3_header, max_row=t3_fin), titles_from_data=True)
    g_torta.set_categories(Reference(ws_res, min_col=1, min_row=t3_inicio, max_row=t3_fin))
    g_torta.dataLabels = DataLabelList()
    g_torta.dataLabels.showPercent = True
    g_torta.dataLabels.showCatName = True
    g_torta.dataLabels.showVal = False
    g_torta.dataLabels.showLegendKey = False
    ws_graf.add_chart(g_torta, "B24")

    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    try:
        wb.save(ruta_salida)
    except PermissionError:
        return False, f"No se pudo guardar '{ruta_salida.name}' porque está abierto en Excel."
    except OSError as exc:
        return False, f"Error al guardar el Excel: {exc}"

    return True, f"Excel generado en: {ruta_salida}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ciudad", type=str, default=None)
    args = parser.parse_args()
    ok, msg = generar_excel_desde_csv(ciudad_lineas=args.ciudad)
    print(msg)
    sys.exit(0 if ok else 1)
