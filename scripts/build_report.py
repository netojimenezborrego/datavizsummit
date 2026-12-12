#!/usr/bin/env python3
"""Genera el reporte "bien organizado" (datavizsummit/bueno/AcmeSeguros.Report) en PBIR.

Fuente de verdad: _brief/report-spec.md (Design Brief aprobado).
Determinista: mismos ids y mismo JSON en cada ejecucion.

Uso:  python3 scripts/build_report.py
Antes: `powerbi-report-author scaffold datavizsummit/bueno --name AcmeSeguros
        --model-path ../AcmeSeguros.SemanticModel` (ya hecho; el script solo
        reescribe paginas, tema y report.json).
"""
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "datavizsummit/bueno/AcmeSeguros.Report"
DEF = REPORT / "definition"
THEME_SRC = ROOT / "design-system/out/acme/Main_Theme.json"
THEME_FILE = "acme_DVF.json"  # mismo nombre que registra `build.py --apply` (apply lo reemplaza en sitio)

VISUAL_SCHEMA = ("https://developer.microsoft.com/json-schemas/fabric/item/report/"
                 "definition/visualContainer/2.9.0/schema.json")
PAGE_SCHEMA = ("https://developer.microsoft.com/json-schemas/fabric/item/report/"
               "definition/page/2.1.0/schema.json")

W, H, MARGIN, GUTTER, N = 1920, 1080, 32, 24, 12
CW = (W - 2 * MARGIN - (N - 1) * GUTTER) / N
RH = (H - 2 * MARGIN - (N - 1) * GUTTER) / N


# ----------------------------------------------------------------- helpers
def hid(*parts):
    return hashlib.sha1("|".join(parts).encode()).hexdigest()[:20]


def hid_uuid(*parts):
    h = hashlib.sha1("|".join(parts).encode()).hexdigest()
    return f"{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:32]}"


def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def s(text):
    return lit("'" + text.replace("'", "''") + "'")


def num(n):
    return lit(f"{n}D")


def boolean(b):
    return lit("true" if b else "false")


def col_field(table, prop):
    return {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": prop}}


def meas_field(table, prop):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": table}}, "Property": prop}}


def proj(kind, table, prop, active=None, name=None):
    """name: texto que ve el usuario (ejes, encabezados, leyendas) en lugar del nombre del campo."""
    f = col_field(table, prop) if kind == "col" else meas_field(table, prop)
    p = {"field": f, "queryRef": f"{table}.{prop}", "nativeQueryRef": prop}
    if name:
        p["displayName"] = name
    if active is not None:
        p["active"] = active
    return p


def mproj(prop, name=None):
    return proj("meas", "Medidas", prop, name=name)


def region(c1, r1, c2, r2):
    x = MARGIN + (c1 - 1) * (CW + GUTTER)
    y = MARGIN + (r1 - 1) * (RH + GUTTER)
    w = (c2 - c1) * CW + (c2 - c1 - 1) * GUTTER
    h = (r2 - r1) * RH + (r2 - r1 - 1) * GUTTER
    return round(x), round(y), round(w), round(h)


def fx_color(measure_name, table=None):
    """Color enlazado a una medida: las _Color viven en Tokens (ruta Excel); las de color
    con significado (Color ...) viven en Medidas y a su vez leen de Tokens."""
    table = table or ("Tokens" if measure_name.startswith("_") else "Medidas")
    return {"solid": {"color": {"expr": {"Measure": {
        "Expression": {"SourceRef": {"Entity": table}}, "Property": measure_name}}}}}


def vco(title=None, alt=None, preset=None, padding=None):
    o = {}
    if title:
        o["title"] = [{"properties": {"show": boolean(True), "text": s(title)}}]
        o["subTitle"] = [{"properties": {"show": boolean(False)}}]  # evita el subtitulo automatico en ingles
    if alt:
        o["general"] = [{"properties": {"altText": s(alt)}}]
    if preset:
        o["stylePreset"] = [{"properties": {"name": s(preset)}}]
    if padding is not None:
        o["padding"] = [{"properties": {k: num(padding) for k in ("top", "bottom", "left", "right")}}]
    return o


def sort_def(table, prop, kind, direction):
    f = col_field(table, prop) if kind == "col" else meas_field(table, prop)
    return {"sort": [{"field": f, "direction": direction}]}


class Page:
    def __init__(self, key, display, title, extra=None):
        self.key, self.display, self.title = key, display, title
        self.extra = extra or {}
        self.id = hid("page", key)
        self.visuals = []
        self.z = 0

    def add(self, vid, rect, body, vcos=None, query=None, objects=None, tab=None, sync=None):
        x, y, w, h = rect
        self.z += 1000
        visual = dict(body)
        if query:
            visual["query"] = query
        if objects:
            visual["objects"] = objects
        if vcos:
            visual["visualContainerObjects"] = vcos
        if sync:
            visual["syncGroup"] = {"groupName": sync, "fieldChanges": True, "filterChanges": True}
        self.visuals.append({
            "$schema": VISUAL_SCHEMA,
            "name": hid(self.key, vid),
            "position": {"x": x, "y": y, "z": self.z, "height": h, "width": w,
                         "tabOrder": self.z},
            "visual": visual,
        })


# ------------------------------------------------------------- componentes
def textbox(page, vid, rect, text, size="20px", bold=False, color=None):
    run = {"value": text, "textStyle": {"fontSize": size}}
    if color:
        run["textStyle"]["color"] = color
    if bold:
        run["textStyle"]["fontWeight"] = "bold"
    page.add(vid, rect, {"visualType": "textbox"},
             objects={"general": [{"properties": {"paragraphs": [
                 {"textRuns": [run], "horizontalTextAlignment": "left"}]}}]})


def title_box(page, rect):
    textbox(page, "page_title", rect, page.title, size="22px", bold=True, color=TITLE_COLOR)


def navigator(page, rect):
    page.add("page_nav", rect, {"visualType": "pageNavigator"},
             objects={"pages": [{"properties": {"showHiddenPages": boolean(False),
                                                "showTooltipPages": boolean(False)}}]},
             vcos=vco(alt="Navegacion entre las tres paginas del reporte: Resumen, "
                          "Detalle de rechazos y Mantenimiento."))


def slicer(page, vid, rect, table, column, mode, label, alt, sync=None, single=False, default=None):
    objects = {"data": [{"properties": {"mode": s(mode)}}],
               "header": [{"properties": {"show": boolean(True), "text": s(label)}}]}
    if single:
        objects["selection"] = [{"properties": {"strictSingleSelect": boolean(True)}}]
    if default is not None:
        objects["general"] = [{"properties": {"filter": {"filter": {
            "Version": 2,
            "From": [{"Name": "t", "Entity": table, "Type": 0}],
            "Where": [{"Condition": {"In": {
                "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}},
                                            "Property": column}}],
                "Values": [[{"Literal": {"Value": default}}]]}}}]}}}}]
    page.add(vid, rect, {"visualType": "slicer"},
             query={"queryState": {"Values": {"projections": [proj("col", table, column)]}}},
             objects=objects, vcos=vco(alt=alt, padding=8), sync=sync)


def label_card(page, vid, rect, measure, label, alt):
    """Tarjeta de texto pequeña (sin acento) para el periodo comparado."""
    page.add(vid, rect, {"visualType": "cardVisual"},
             query={"queryState": {"Data": {"projections": [mproj(measure)]}}},
             objects={
                 "value": [{"properties": {"fontSize": num(12), "bold": boolean(False)},
                            "selector": {"id": "default"}}],
                 "label": [{"properties": {"text": s(label)}, "selector": {"id": "default"}}],
                 "outline": [{"properties": {"show": boolean(False)}, "selector": {"id": "default"}}]},
             vcos=vco(alt=alt))


def kpi(page, vid, rect, base, label, color_measure, tips, alt):
    """KPI del año de referencia: valor, variación frente al año anterior (color semántico
    del Excel) y tendencia mensual en la propia tarjeta (necesita ~230 px de alto)."""
    ref = {"data": [{"dataViewWildcard": {"matchingOption": 0}}],
           "metadata": f"Medidas.{base} (año ref.)", "id": hid_uuid("ref", base), "order": 0}
    page.add(vid, rect, {"visualType": "cardVisual"},
             query={"queryState": {
                 "Data": {"projections": [mproj(f"{base} (año ref.)", label)]},
                 "TrendVisualCategory": {"projections": [proj("col", "DimDate", "Month", name="Mes")]},
                 "Tooltips": {"projections": [mproj(m, n) for m, n in tips]}}},
             objects={
                 "value": [{"properties": {"fontColor": fx_color(color_measure)},
                            "selector": {"id": "default"}}],
                 "label": [{"properties": {"text": s(label)}, "selector": {"id": "default"}}],
                 "accentBar": [{"properties": {"show": boolean(True),
                                               "color": fx_color(color_measure)},
                                "selector": {"id": "default"}}],
                 "outline": [{"properties": {"show": boolean(False)}, "selector": {"id": "default"}}],
                 # etiqueta de referencia: variacion frente al año anterior, color semantico del Excel.
                 # El selector (comodin + metadata + id + order) es el que Power BI necesita para pintarla.
                 "referenceLabel": [{"properties": {"value": {"expr": meas_field("Medidas", f"Var. {base}")}},
                                     "selector": ref}],
                 "referenceLabelValue": [{"properties": {
                     "valueFontColor": {"solid": {"color": {"expr": meas_field("Medidas", f"Color Var. {base}")}}}},
                     "selector": ref}],
                 "trendVisualLibrary": [{"properties": {"show": boolean(True), "chartType": s("line"),
                                                        "showTooltip": boolean(True)}}],
                 "lineTrendVisual": [{"properties": {"lineShape": s("linear"),
                                                     "fillArea": boolean(True),
                                                     "fillAreaTransparency": num(85)}}],
             },
             vcos={**vco(alt=alt, preset="DVF KPI Primary"),
                   "visualTooltip": [{"properties": {"show": boolean(True)}}]})


def tip_page_ref(page_id):
    return {"visualTooltip": [{"properties": {"show": boolean(True), "type": s("Canvas"),
                                              "section": s(page_id)}}]}


def line_chart(page, vid, rect, title, cat, now, prev, color_now, color_prev, tips, alt):
    """Año de referencia (marca, con etiquetas) frente al anterior (neutro, sin etiquetas)."""
    page.add(vid, rect, {"visualType": "lineChart"},
             query={"queryState": {
                 "Category": {"projections": [proj("col", *cat, name="Mes")]},
                 "Y": {"projections": [mproj(now[0], now[1]), mproj(prev[0], prev[1])]},
                 "Tooltips": {"projections": [mproj(m, n) for m, n in tips]}}},
             objects={
                 "dataPoint": [
                     {"properties": {"fill": fx_color(color_now)},
                      "selector": {"metadata": f"Medidas.{now[0]}"}},
                     {"properties": {"fill": fx_color(color_prev)},
                      "selector": {"metadata": f"Medidas.{prev[0]}"}}],
                 "lineStyles": [
                     {"properties": {"lineChartType": s("linear"), "strokeWidth": num(3)}},
                     {"properties": {"strokeWidth": num(2), "lineStyle": s("dashed")},
                      "selector": {"metadata": f"Medidas.{prev[0]}"}}],
                 "labels": [
                     {"properties": {"show": boolean(True)}},
                     {"properties": {"showSeries": boolean(False)},
                      "selector": {"metadata": f"Medidas.{prev[0]}"}}],
                 "valueAxis": [{"properties": {"show": boolean(False), "gridlineShow": boolean(False)}}],
                 "legend": [{"properties": {"show": boolean(True), "position": s("Top")}}]},
             vcos=vco(title=title, alt=alt))


def bar_chart(page, vid, rect, vtype, title, cat, meas, color_measure, alt, tips=(), tip_page=None):
    """Una sola serie con etiquetas de datos; el eje de valores sobra y se oculta."""
    query = {"queryState": {
        "Category": {"projections": [proj("col", cat[0], cat[1], name=cat[2])]},
        "Y": {"projections": [mproj(meas[0], meas[1])]}},
        "sortDefinition": sort_def("Medidas", meas[0], "meas", "Descending")}
    if tips:
        query["queryState"]["Tooltips"] = {"projections": [mproj(m, n) for m, n in tips]}
    vcos = vco(title=title, alt=alt)
    if tip_page:
        vcos.update(tip_page_ref(tip_page))
    page.add(vid, rect, {"visualType": vtype}, query=query,
             objects={"dataPoint": [{"properties": {"fill": fx_color(color_measure)},
                                     "selector": {"data": [{"roles": ["Category"]}]}}],
                      "valueAxis": [{"properties": {"show": boolean(False), "gridlineShow": boolean(False)}}],
                      "categoryAxis": [{"properties": {"showAxisTitle": boolean(False)}}]},
             vcos=vcos)


def table(page, vid, rect, title, cols, sort, alt, colors=None):
    """cols: (kind, table, field, encabezado). colors: {medida: medida de color fx}."""
    projections = [proj(k, t, p, name=n) for (k, t, p, n) in cols]
    objects = {"columnHeaders": [{"properties": {
        "autoSizeColumnWidth": boolean(True), "columnAdjustment": s("growToFit")}}]}
    if colors:
        objects["values"] = [
            {"properties": {"fontColor": {"solid": {"color": {"expr": meas_field("Medidas", c)}}}},
             "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}],
                          "metadata": f"Medidas.{m}"}} for m, c in colors.items()]
    page.add(vid, rect, {"visualType": "tableEx"},
             query={"queryState": {"Values": {"projections": projections}},
                    "sortDefinition": sort_def(*sort)},
             objects=objects, vcos=vco(title=title, alt=alt, preset="DVF Comfortable"))


def heatmap(page, vid, rect, title, alt, tip_page=None):
    measure = "% Rechazado"
    sel = {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": f"Medidas.{measure}"}
    vcos = vco(title=title, alt=alt, preset="DVF Comfortable")
    if tip_page:
        vcos.update(tip_page_ref(tip_page))
    page.add(vid, rect, {"visualType": "pivotTable"},
             query={"queryState": {
                 "Rows": {"projections": [proj("col", "DimRegion", "Region", name="Región")]},
                 "Columns": {"projections": [proj("col", "DimProduct", "ProductLine", name="Línea")]},
                 "Values": {"projections": [mproj(measure)]}},
                 "sortDefinition": sort_def("DimRegion", "Region", "col", "Ascending")},
             objects={
                 "columnHeaders": [{"properties": {
                     "autoSizeColumnWidth": boolean(True), "columnAdjustment": s("growToFit")}}],
                 "values": [{"properties": {
                     "backColor": {"solid": {"color": {"expr": meas_field("Medidas", "Fondo % Rechazado")}}},
                     "fontColor": {"solid": {"color": {"expr": meas_field("Medidas", "Texto % Rechazado")}}}},
                     "selector": sel}]},
             vcos=vcos)


# ------------------------------------------------------------------ paginas
NAV = "Resumen | Detalle de rechazos | Mantenimiento"
TITLE_COLOR = "#1F3A5F"  # text.heading del tema: mismo color que los titulos de visual
FILTER_H = 76
Y_FILTERS = MARGIN + round(RH) + GUTTER           # fila de filtros, igual en todas las paginas
Y0 = Y_FILTERS + FILTER_H + GUTTER                # arranque del contenido
BOTTOM = H - MARGIN
DEFAULT_YEAR = "2026L"                            # ultimo año con datos (hasta noviembre)
FILTERS = [("year_slicer", "DimDate", "Year", "Año"),
           ("line_slicer", "DimProduct", "ProductLine", "Línea de producto"),
           ("region_slicer", "DimRegion", "Region", "Región"),
           ("channel_slicer", "DimChannel", "Channel", "Canal")]
TIP_PAGE = hid("page", "tip")
TIP_REJ = hid("page", "tip_rej")


def band(c1, c2, y, h):
    x1, _, w, _ = region(c1, 1, c2, 2)
    return x1, y, w, h


def filter_row(p):
    """Mismos desplegables, misma posicion y mismo estilo en cada pagina, y a la derecha
    el periodo que se compara. El año es de seleccion unica (por defecto el ultimo)."""
    x, _, w, _ = region(1, 1, 9, 2)
    sw = round((w - 3 * GUTTER) / 4)
    for i, (vid, t, c, label) in enumerate(FILTERS):
        year = c == "Year"
        slicer(p, vid, (x + i * (sw + GUTTER), Y_FILTERS, sw, FILTER_H), t, c, "Dropdown", label,
               f"Filtro desplegable por {label.lower()}.", sync=c,
               single=year, default=DEFAULT_YEAR if year else None)
    label_card(p, "period_card", band(9, 13, Y_FILTERS, FILTER_H), "Periodo de referencia",
               "Periodo comparado", "Tarjeta: periodo del año seleccionado y periodo del año anterior con el que se compara.")


def page1():
    p = Page("p1", "Resumen", "Siniestros: ¿pagamos más y cerramos antes que el año pasado?")
    title_box(p, region(1, 1, 9, 2))
    navigator(p, region(9, 1, 13, 2))
    filter_row(p)
    kh = 230
    kx, _, kw, _ = region(1, 1, 13, 2)
    cw4 = round((kw - 3 * GUTTER) / 4)
    specs = [
        ("kpi_claims", "Siniestros", "_Color Seed Brand Primary",
         [("Siniestros (año ant.)", "Año anterior"), ("Siniestros abiertos", "Abiertos")],
         "Tarjeta: siniestros del año, variación frente al año anterior y tendencia mensual."),
        ("kpi_paid_rate", "% Pagado", "_Color Sentiment Positive Base",
         [("% Pagado (año ant.)", "Año anterior"), ("% Rechazado", "% Rechazado")],
         "Tarjeta: porcentaje pagado, variación en puntos frente al año anterior y tendencia mensual."),
        ("kpi_paid_amount", "Importe pagado", "_Color Seed Brand Accent",
         [("Importe pagado (año ant.)", "Año anterior"), ("% Cobertura", "Cobertura")],
         "Tarjeta: importe pagado, variación frente al año anterior y tendencia mensual."),
        ("kpi_days", "Días medios de cierre", "_Color Sentiment Warning Base",
         [("Días medios de cierre (año ant.)", "Año anterior"),
          ("Días medios de cierre (pagados)", "Días (solo pagados)")],
         "Tarjeta: días medios de cierre, variación en días frente al año anterior y tendencia mensual."),
    ]
    for i, (vid, base, colr, tips, alt) in enumerate(specs):
        kpi(p, vid, (kx + i * (cw4 + GUTTER), Y0, cw4, kh), base, base, colr, tips, alt)
    y2 = Y0 + kh + GUTTER
    mid = y2 + round((BOTTOM - y2 - GUTTER) * 0.52)
    line_chart(p, "claims_trend", band(1, 7, y2, mid - y2),
               "Siniestros por mes frente al año anterior",
               ("DimDate", "Month"), ("Siniestros (año ref.)", "Año seleccionado"),
               ("Siniestros (año ant.)", "Año anterior"),
               "_Color Seed Brand Primary", "_Color Neutral 400",
               [("Var. Siniestros", "Variación"), ("Importe pagado (año ref.)", "Importe pagado")],
               "Gráfico de líneas: siniestros de cada mes del año seleccionado frente al mismo mes del año anterior.")
    bar_chart(p, "claims_by_line", band(7, 13, y2, mid - y2), "barChart", "Siniestros por línea de producto",
              ("DimProduct", "ProductLine", "Línea"), ("Siniestros", "Siniestros"), "_Color Seed Brand Primary",
              "Gráfico de barras: siniestros por línea de producto, de mayor a menor.", tip_page=TIP_PAGE)
    table(p, "product_detail", band(1, 13, mid + GUTTER, BOTTOM - mid - GUTTER), "Detalle por producto", [
        ("col", "DimProduct", "ProductName", "Producto"),
        ("meas", "Medidas", "Siniestros", "Siniestros"),
        ("meas", "Medidas", "Siniestros (año ant.)", "Año anterior"),
        ("meas", "Medidas", "Var. Siniestros", "Variación"),
        ("meas", "Medidas", "Importe pagado", "Importe pagado"),
        ("meas", "Medidas", "% Pagado", "% Pagado"),
        ("meas", "Medidas", "Var. % Pagado", "Var. % Pagado"),
        ("meas", "Medidas", "Días medios de cierre", "Días de cierre"),
        ("meas", "Medidas", "Var. Días medios de cierre", "Var. días")],
        ("Medidas", "Siniestros", "meas", "Descending"),
        "Tabla: por producto, siniestros y variación, importe pagado, porcentaje pagado y días de cierre.",
        colors={"Var. Siniestros": "Color Var. Siniestros", "Var. % Pagado": "Color Var. % Pagado",
                "Var. Días medios de cierre": "Color Var. Días medios de cierre"})
    return p


def page2():
    p = Page("p2", "Detalle de rechazos",
             "¿Dónde se concentran los rechazos? Producto, región y canal")
    title_box(p, region(1, 1, 9, 2))
    navigator(p, region(9, 1, 13, 2))
    filter_row(p)
    hh = round((BOTTOM - Y0 - 2 * GUTTER) * 0.36)
    y2 = Y0 + hh + GUTTER
    mh = round((BOTTOM - Y0 - 2 * GUTTER) * 0.32)
    y3 = y2 + mh + GUTTER
    heatmap(p, "rejection_heatmap", band(1, 13, Y0, hh),
            "% Rechazado por región y línea: en rojo, por encima de la media",
            "Matriz: porcentaje de rechazo por región y línea de producto; las celdas por encima de la media se marcan en rojo.",
            tip_page=TIP_REJ)
    bar_chart(p, "paid_by_channel", band(1, 7, y2, mh), "barChart",
              "% Pagado por canal: el canal más bajo, resaltado",
              ("DimChannel", "Channel", "Canal"), ("% Pagado", "% Pagado"), "Color % Pagado por canal",
              "Gráfico de barras: porcentaje de siniestros pagados por canal; el canal más bajo va en color de realce.",
              tips=[("Siniestros", "Siniestros"), ("% Rechazado", "% Rechazado"), ("Var. % Pagado", "Var. % Pagado")])
    bar_chart(p, "days_by_line", band(7, 13, y2, mh), "columnChart",
              "Días medios de cierre por línea: en ámbar, más lentas que la media",
              ("DimProduct", "ProductLine", "Línea"), ("Días medios de cierre", "Días de cierre"),
              "Color Días por línea",
              "Gráfico de columnas: días medios de cierre por línea; las más lentas que la media van en ámbar.",
              tip_page=TIP_PAGE)
    table(p, "product_table", band(1, 13, y3, BOTTOM - y3), "Productos con más importe y rechazos", [
        ("col", "DimProduct", "ProductName", "Producto"),
        ("meas", "Medidas", "Siniestros", "Siniestros"),
        ("meas", "Medidas", "Siniestros rechazados", "Rechazados"),
        ("meas", "Medidas", "% Rechazado", "% Rechazado"),
        ("meas", "Medidas", "Importe reclamado", "Importe reclamado"),
        ("meas", "Medidas", "Importe pagado", "Importe pagado")],
        ("Medidas", "Siniestros", "meas", "Descending"),
        "Tabla: siniestros, rechazados, porcentaje rechazado e importes por producto.")
    return p


def page3():
    p = Page("p3", "Mantenimiento", "Cómo se mantiene este reporte: un color, una sola fuente")
    title_box(p, region(1, 1, 9, 2))
    navigator(p, region(9, 1, 13, 2))
    textbox(p, "text_source", band(1, 5, Y_FILTERS, 160),
            "Una fuente de verdad. El color vive en el archivo del cliente (tres colores de "
            "marca y una tipografía). El build genera el tema, el Excel de tokens, las medidas "
            "y la documentación.", size="22px")
    textbox(p, "text_routes", band(5, 9, Y_FILTERS, 160),
            "Dos vías. El Excel del Lakehouse cambia lo enlazado por fx al actualizar el "
            "modelo: barras, líneas, KPIs, variaciones y la matriz de rechazos. El tema cambia "
            "todo lo demás al aplicarlo.", size="22px")
    textbox(p, "text_checklist", band(9, 13, Y_FILTERS, 160),
            "Antes de publicar. Validación en PASSED, Excel y tema actualizados a la vez, "
            "reporte revisado página por página en Power BI Desktop.", size="22px")
    y = Y_FILTERS + 160 + GUTTER
    table(p, "token_table", band(1, 13, y, BOTTOM - y), "Tokens leídos del Lakehouse (Tokens.xlsx)", [
        ("col", "Tokens", "category", "Categoría"), ("col", "Tokens", "token_id", "Token"),
        ("col", "Tokens", "value", "Valor"), ("col", "Tokens", "tier", "Nivel")],
        ("Tokens", "category", "col", "Ascending"),
        "Tabla: tokens de diseño (categoría, identificador, valor y nivel) leídos del Lakehouse.")
    return p


def tooltip_page(key, display, measures, colors, alt):
    """Página de tooltip (320x240): ficha de la celda o barra sobre la que pasa el ratón.
    colors: {medida: medida de color fx} para los valores con color semántico."""
    p = Page(key, display, "", extra={
        "type": "Tooltip",
        "pageBinding": {"name": hid("binding", key), "type": "Tooltip", "parameters": []},
        "visibility": "HiddenInViewMode", "width": 320, "height": 240,
        "displayOption": "ActualSize"})
    # una tarjeta por valor en rejilla de 2 columnas (la tarjeta multivalor no reparte bien en 320 px)
    cols, gap, pad = 2, 8, 8
    rows = -(-len(measures) // cols)
    w = (320 - 2 * pad - (cols - 1) * gap) // cols
    h = (240 - 2 * pad - (rows - 1) * gap) // rows
    for i, (m, n) in enumerate(measures):
        x, y = pad + (i % cols) * (w + gap), pad + (i // cols) * (h + gap)
        value = {"fontSize": num(16)}
        if m in colors:
            value["fontColor"] = {"solid": {"color": {"expr": meas_field("Medidas", colors[m])}}}
        p.add(f"tip_{i}", (x, y, w, h), {"visualType": "cardVisual"},
              query={"queryState": {"Data": {"projections": [mproj(m, n)]}}},
              objects={
                  "value": [{"properties": value, "selector": {"id": "default"}}],
                  "label": [{"properties": {"text": s(n), "fontSize": num(10)}, "selector": {"id": "default"}}],
                  "outline": [{"properties": {"show": boolean(False)}, "selector": {"id": "default"}}],
},
              vcos=vco(alt=f"{alt} {n}."))
    return p


def tooltip_pages():
    return [
        tooltip_page("tip", "Tooltip ficha",
                     [("Siniestros", "Siniestros"), ("Var. Siniestros", "vs. año anterior"),
                      ("% Pagado", "% Pagado"), ("% Rechazado", "% Rechazado"),
                      ("Importe pagado", "Importe pagado"), ("Días medios de cierre", "Días de cierre")],
                     {"Var. Siniestros": "Color Var. Siniestros"},
                     "Ficha de tooltip: siniestros, variación, porcentajes, importe y días de cierre."),
        tooltip_page("tip_rej", "Tooltip rechazo",
                     [("% Rechazado", "% Rechazado"), ("% Rechazado medio", "Media"),
                      ("Diferencia vs. media", "Diferencia"), ("Siniestros rechazados", "Rechazados")],
                     {"Diferencia vs. media": "Color Diferencia vs. media"},
                     "Ficha de tooltip: porcentaje rechazado de la celda, la media y la diferencia en puntos."),
    ]


# --------------------------------------------------------------------- main
def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    pages = [page1(), page2(), page3(), *tooltip_pages()]

    # paginas y visuales (se reescriben por completo)
    pages_dir = DEF / "pages"
    if pages_dir.exists():
        shutil.rmtree(pages_dir)
    for pg in pages:
        write_json(pages_dir / pg.id / "page.json", {
            "$schema": PAGE_SCHEMA, "name": pg.id, "displayName": pg.display,
            "displayOption": "FitToPage", "height": H, "width": W, **pg.extra})
        for v in pg.visuals:
            write_json(pages_dir / pg.id / "visuals" / v["name"] / "visual.json", v)
    write_json(pages_dir / "pages.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/"
                   "definition/pagesMetadata/1.1.0/schema.json",
        "pageOrder": [pg.id for pg in pages], "activePageName": pages[0].id})

    # tema del Design System como recurso registrado
    res = REPORT / "StaticResources/RegisteredResources"
    if res.exists():
        shutil.rmtree(res)
    res.mkdir(parents=True)
    shutil.copy(THEME_SRC, res / THEME_FILE)

    rp = DEF / "report.json"
    rep = json.loads(rp.read_text())
    rep["themeCollection"]["customTheme"] = {
        "name": THEME_FILE,
        "reportVersionAtImport": {"visual": "2.11.0", "report": "3.4.0", "page": "2.3.1"},
        "type": "RegisteredResources"}
    pkgs = [p for p in rep["resourcePackages"] if p["name"] != "RegisteredResources"]
    pkgs.append({"name": "RegisteredResources", "type": "RegisteredResources",
                 "items": [{"name": THEME_FILE, "path": THEME_FILE, "type": "CustomTheme"}]})
    rep["resourcePackages"] = pkgs
    # panel de filtros cerrado al abrir: los filtros que importan ya estan en la pagina
    rep.setdefault("objects", {})["outspacePane"] = [
        {"properties": {"expanded": boolean(False)}}]
    write_json(rp, rep)
    print(f"OK: {len(pages)} paginas, {sum(len(p.visuals) for p in pages)} visuales")


if __name__ == "__main__":
    main()
