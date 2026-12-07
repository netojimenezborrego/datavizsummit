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


def proj(kind, table, prop, active=None):
    f = col_field(table, prop) if kind == "col" else meas_field(table, prop)
    p = {"field": f, "queryRef": f"{table}.{prop}", "nativeQueryRef": prop}
    if active is not None:
        p["active"] = active
    return p


def mproj(prop):
    return proj("meas", "Medidas", prop)


def region(c1, r1, c2, r2):
    x = MARGIN + (c1 - 1) * (CW + GUTTER)
    y = MARGIN + (r1 - 1) * (RH + GUTTER)
    w = (c2 - c1) * CW + (c2 - c1 - 1) * GUTTER
    h = (r2 - r1) * RH + (r2 - r1 - 1) * GUTTER
    return round(x), round(y), round(w), round(h)


def fx_color(measure_name):
    """Color enlazado a una medida _Color de la tabla Tokens (ruta Excel)."""
    return {"solid": {"color": {"expr": {"Measure": {
        "Expression": {"SourceRef": {"Entity": "Tokens"}}, "Property": measure_name}}}}}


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
    def __init__(self, key, display, title):
        self.key, self.display, self.title = key, display, title
        self.id = hid("page", key)
        self.visuals = []
        self.z = 0

    def add(self, vid, rect, body, vcos=None, query=None, objects=None, tab=None):
        x, y, w, h = rect
        self.z += 1000
        visual = dict(body)
        if query:
            visual["query"] = query
        if objects:
            visual["objects"] = objects
        if vcos:
            visual["visualContainerObjects"] = vcos
        self.visuals.append({
            "$schema": VISUAL_SCHEMA,
            "name": hid(self.key, vid),
            "position": {"x": x, "y": y, "z": self.z, "height": h, "width": w,
                         "tabOrder": self.z},
            "visual": visual,
        })


# ------------------------------------------------------------- componentes
def textbox(page, vid, rect, text, size="20px", bold=False):
    run = {"value": text, "textStyle": {"fontSize": size}}
    if bold:
        run["textStyle"]["fontWeight"] = "bold"
    page.add(vid, rect, {"visualType": "textbox"},
             objects={"general": [{"properties": {"paragraphs": [
                 {"textRuns": [run], "horizontalTextAlignment": "left"}]}}]})


def title_box(page, rect):
    textbox(page, "page_title", rect, page.title, size="22px", bold=True)


def navigator(page, rect):
    page.add("page_nav", rect, {"visualType": "pageNavigator"},
             vcos=vco(alt="Navegacion entre las tres paginas del reporte: Resumen, "
                          "Detalle de rechazos y Mantenimiento."))


def slicer(page, vid, rect, table, column, mode, label, alt):
    page.add(vid, rect, {"visualType": "slicer"},
             query={"queryState": {"Values": {"projections": [proj("col", table, column)]}}},
             objects={"data": [{"properties": {"mode": s(mode)}}],
                      "header": [{"properties": {"show": boolean(True), "text": s(label)}}]},
             vcos=vco(alt=alt, padding=8))


def kpi(page, vid, rect, measure, context, color_measure, alt):
    page.add(vid, rect, {"visualType": "cardVisual"},
             query={"queryState": {
                 "Data": {"projections": [mproj(measure)]},
                 "Tooltips": {"projections": [mproj(context)]}}},
             objects={
                 "value": [{"properties": {"fontColor": fx_color(color_measure)},
                            "selector": {"id": "default"}}],
                 "accentBar": [{"properties": {"show": boolean(True),
                                               "color": fx_color(color_measure)},
                                "selector": {"id": "default"}}],
             },
             vcos={**vco(alt=alt, preset="DVF KPI Primary"),
                   "visualTooltip": [{"properties": {"show": boolean(True)}}]})


def line_chart(page, vid, rect, title, cat, meas, color_measure, alt):
    page.add(vid, rect, {"visualType": "lineChart"},
             query={"queryState": {
                 "Category": {"projections": [proj("col", *cat)]},
                 "Y": {"projections": [mproj(meas)]}},
                 "sortDefinition": sort_def(cat[0], cat[1], "col", "Ascending")},
             objects={
                 "dataPoint": [{"properties": {"fill": fx_color(color_measure)},
                                "selector": {"data": [{"roles": ["Category"]}]}}],
                 "lineStyles": [{"properties": {"strokeColor": fx_color(color_measure)}}]},
             vcos=vco(title=title, alt=alt))


def bar_chart(page, vid, rect, vtype, title, cat, meas, color_measure, alt, fx=True):
    objects = None
    if fx:
        objects = {"dataPoint": [{"properties": {"fill": fx_color(color_measure)},
                                  "selector": {"data": [{"roles": ["Category"]}]}}]}
    page.add(vid, rect, {"visualType": vtype},
             query={"queryState": {
                 "Category": {"projections": [proj("col", *cat)]},
                 "Y": {"projections": [mproj(meas)]}},
                 "sortDefinition": sort_def("Medidas", meas, "meas", "Descending")},
             objects=objects, vcos=vco(title=title, alt=alt))


def table(page, vid, rect, title, cols, sort, alt):
    projections = [proj(k, t, p) for (k, t, p) in cols]
    objects = {"columnHeaders": [{"properties": {
        "autoSizeColumnWidth": boolean(True), "columnAdjustment": s("growToFit")}}]}
    page.add(vid, rect, {"visualType": "tableEx"},
             query={"queryState": {"Values": {"projections": projections}},
                    "sortDefinition": sort_def(*sort)},
             objects=objects, vcos=vco(title=title, alt=alt, preset="DVF Comfortable"))


def heatmap(page, vid, rect, title, alt):
    measure = "% Rechazado"
    gradient = {"solid": {"color": {"expr": {"FillRule": {
        "Input": {"SelectRef": {"ExpressionName": f"Medidas.{measure}"}},
        "FillRule": {"linearGradient2": {
            "min": {"color": {"Literal": {"Value": "'#F4E4E4'"}}},
            "max": {"color": {"Literal": {"Value": "'#B34E4E'"}}},
            "nullColoringStrategy": {"strategy": {"Literal": {"Value": "'noColor'"}}}}}}}}}}
    page.add(vid, rect, {"visualType": "pivotTable"},
             query={"queryState": {
                 "Rows": {"projections": [proj("col", "DimRegion", "Region")]},
                 "Columns": {"projections": [proj("col", "DimProduct", "ProductLine")]},
                 "Values": {"projections": [mproj(measure)]}},
                 "sortDefinition": sort_def("DimRegion", "Region", "col", "Ascending")},
             objects={
                 "columnHeaders": [{"properties": {
                     "autoSizeColumnWidth": boolean(True), "columnAdjustment": s("growToFit")}}],
                 "values": [{"properties": {"backColor": gradient},
                             "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}],
                                          "metadata": f"Medidas.{measure}"}}]},
             vcos=vco(title=title, alt=alt, preset="DVF Comfortable"))


# ------------------------------------------------------------------ paginas
NAV = "Resumen | Detalle de rechazos | Mantenimiento"


def page1():
    p = Page("p1", "Resumen", "Siniestros 2024-2025: ¿cuánto se paga y cuánto tarda en cerrarse?")
    title_box(p, region(1, 1, 6, 2))
    navigator(p, region(6, 1, 9, 2))
    # tres segmentaciones en linea dentro de la region `filters`
    fx, fy, fw, _ = region(9, 1, 13, 2)
    sw = round((fw - 2 * GUTTER) / 3)
    for i, (vid, t, c, label) in enumerate([
            ("year_slicer", "DimDate", "Year", "Año"),
            ("line_slicer", "DimProduct", "ProductLine", "Línea de producto"),
            ("region_slicer", "DimRegion", "Region", "Región")]):
        slicer(p, vid, (fx + i * (sw + GUTTER), fy, sw, 80), t, c, "Dropdown", label,
               f"Filtro desplegable por {label.lower()}.")
    kx, ky, kw, kh = region(1, 2, 13, 4)
    cw4 = round((kw - 3 * GUTTER) / 4)
    specs = [
        ("kpi_claims", "Siniestros", "Siniestros abiertos", "_Color Seed Brand Primary",
         "Tarjeta: total de siniestros; el tooltip muestra cuántos siguen abiertos."),
        ("kpi_paid_rate", "% Pagado", "% Rechazado", "_Color Sentiment Positive Base",
         "Tarjeta: porcentaje de siniestros pagados; el tooltip muestra el porcentaje rechazado."),
        ("kpi_paid_amount", "Importe pagado", "% Cobertura", "_Color Seed Brand Accent",
         "Tarjeta: importe pagado; el tooltip muestra la cobertura sobre lo reclamado."),
        ("kpi_days", "Días medios de cierre", "Días medios de cierre (pagados)",
         "_Color Sentiment Warning Base",
         "Tarjeta: días medios de cierre; el tooltip muestra los días de los siniestros pagados."),
    ]
    for i, (vid, m, ctx, colr, alt) in enumerate(specs):
        kpi(p, vid, (kx + i * (cw4 + GUTTER), ky, cw4, kh), m, ctx, colr, alt)
    line_chart(p, "claims_trend", region(1, 4, 7, 9), "Siniestros por mes",
               ("DimDate", "MonthStart"), "Siniestros", "_Color Seed Brand Primary",
               "Gráfico de líneas: siniestros por mes de 2024 a 2025.")
    bar_chart(p, "claims_by_line", region(7, 4, 13, 9), "barChart", "Siniestros por línea de producto",
              ("DimProduct", "ProductLine"), "Siniestros", "_Color Seed Brand Primary",
              "Gráfico de barras: siniestros por línea de producto, de mayor a menor.")
    table(p, "product_detail", region(1, 9, 13, 13), "Detalle por producto", [
        ("col", "DimProduct", "ProductName"), ("meas", "Medidas", "Siniestros"),
        ("meas", "Medidas", "Importe reclamado"), ("meas", "Medidas", "Importe pagado"),
        ("meas", "Medidas", "% Pagado"), ("meas", "Medidas", "Días medios de cierre")],
        ("Medidas", "Siniestros", "meas", "Descending"),
        "Tabla: siniestros, importes, porcentaje pagado y días de cierre por producto.")
    return p


def page2():
    p = Page("p2", "Detalle de rechazos",
             "¿Dónde se concentran los rechazos? Producto, región y canal")
    title_box(p, region(1, 1, 9, 2))
    navigator(p, region(9, 1, 13, 2))
    rx, ry, rw, rh = region(1, 2, 4, 13)
    items = [("year_slicer", "DimDate", "Year", "Año", 2),
             ("line_slicer", "DimProduct", "ProductLine", "Línea de producto", 4),
             ("region_slicer", "DimRegion", "Region", "Región", 6),
             ("channel_slicer", "DimChannel", "Channel", "Canal", 4)]
    weights = [n + 2 for *_, n in items]
    avail = rh - 3 * GUTTER
    y = ry
    for (vid, t, c, label, _), wgt in zip(items, weights):
        h = round(avail * wgt / sum(weights))
        slicer(p, vid, (rx, y, rw, h), t, c, "Basic", label, f"Filtro de lista por {label.lower()}.")
        y += h + GUTTER
    heatmap(p, "rejection_heatmap", region(4, 2, 13, 6), "% Rechazado por región y línea de producto",
            "Matriz: porcentaje de rechazo por región y línea de producto; más oscuro significa más rechazo.")
    bar_chart(p, "paid_by_channel", region(4, 6, 8, 9), "barChart", "% Pagado por canal",
              ("DimChannel", "Channel"), "% Pagado", "_Color Sentiment Positive Base",
              "Gráfico de barras: porcentaje de siniestros pagados por canal.")
    bar_chart(p, "days_by_line", region(8, 6, 13, 9), "columnChart", "Días medios de cierre por línea",
              ("DimProduct", "ProductLine"), "Días medios de cierre", "_Color Sentiment Warning Base",
              "Gráfico de columnas: días medios de cierre por línea de producto.")
    table(p, "product_table", region(4, 9, 13, 13), "Productos con más importe y rechazos", [
        ("col", "DimProduct", "ProductName"), ("meas", "Medidas", "Siniestros"),
        ("meas", "Medidas", "Importe reclamado"), ("meas", "Medidas", "Importe pagado"),
        ("meas", "Medidas", "% Rechazado")],
        ("Medidas", "Siniestros", "meas", "Descending"),
        "Tabla: siniestros, importes y porcentaje rechazado por producto.")
    return p


def page3():
    p = Page("p3", "Mantenimiento", "Cómo se mantiene este reporte: un color, una sola fuente")
    title_box(p, region(1, 1, 9, 2))
    navigator(p, region(9, 1, 13, 2))
    textbox(p, "text_source", region(1, 2, 5, 8),
            "Una fuente de verdad. El color vive en el archivo del cliente (tres colores de "
            "marca y una tipografía). El build genera el tema, el Excel de tokens, las medidas "
            "y la documentación.", size="26px")
    textbox(p, "text_routes", region(5, 2, 9, 8),
            "Dos vías. El Excel del Lakehouse cambia lo enlazado por fx al actualizar el "
            "modelo. El tema cambia todo lo demás al aplicarlo y sincronizar.", size="26px")
    textbox(p, "text_checklist", region(9, 2, 13, 8),
            "Antes de publicar. Validación en PASSED, Excel y tema actualizados a la vez, "
            "reporte revisado página por página en Power BI Desktop.", size="26px")
    table(p, "token_table", region(1, 8, 13, 13), "Tokens leídos del Lakehouse", [
        ("col", "Tokens", "category"), ("col", "Tokens", "token_id"),
        ("col", "Tokens", "value"), ("col", "Tokens", "tier")],
        ("Tokens", "category", "col", "Ascending"),
        "Tabla: tokens de diseño (categoría, identificador, valor y nivel) leídos del Lakehouse.")
    return p


# --------------------------------------------------------------------- main
def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    pages = [page1(), page2(), page3()]

    # paginas y visuales (se reescriben por completo)
    pages_dir = DEF / "pages"
    if pages_dir.exists():
        shutil.rmtree(pages_dir)
    for pg in pages:
        write_json(pages_dir / pg.id / "page.json", {
            "$schema": PAGE_SCHEMA, "name": pg.id, "displayName": pg.display,
            "displayOption": "FitToPage", "height": H, "width": W})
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
    write_json(rp, rep)
    print(f"OK: {len(pages)} paginas, {sum(len(p.visuals) for p in pages)} visuales")


if __name__ == "__main__":
    main()
