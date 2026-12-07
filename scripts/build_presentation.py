#!/usr/bin/env python3
"""Genera el reporte de presentacion (datavizsummit/presentacion/AcmeSegurosPresentacion.Report).

Especificacion: _brief/presentation-spec.md (8 pestañas). Usa el modelo AcmeSeguros
(AcmePresentacion: tablas Capas, Limpiador, Decisiones, Pasos y medidas Presentacion[HTML ...]) y el
visual personalizado "HTML Content" de AppSource.

Uso:  python3 scripts/build_presentation_model.py && python3 scripts/build_presentation.py
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_report as br  # noqa: E402  (helpers de maquetacion compartidos)

ROOT = br.ROOT
REPORT = ROOT / "datavizsummit/presentacion/AcmeSegurosPresentacion.Report"
DEF = REPORT / "definition"
THEME_FILE = br.THEME_FILE

HTML_TYPE = "htmlContent443BE3AD55E043BF878BED274D3A6865"   # confirmado con el report.json de Desktop
HTML_ROLE = "content"   # confirmado con el visual.json guardado por Desktop


def html(page, vid, rect, measure, alt):
    page.add(vid, rect, {"visualType": HTML_TYPE},
             query={"queryState": {HTML_ROLE: {"projections": [br.proj("meas", "Presentacion", measure)]}}},
             objects={"compatibility": [{"properties": {"legacyRendering": br.lit("false")}}]},
             vcos=br.vco(alt=alt))


def frame(key, display):
    """Pagina sin titulo propio: solo el navegador arriba y un visual HTML que ocupa el resto."""
    p = br.Page(key, display, display)
    p.add("page_nav", br.region(1, 1, 13, 2), {"visualType": "pageNavigator"},
          objects={"text": [{"properties": {"fontSize": br.lit("17D"), "bold": br.boolean(True),
                                                  "leftMargin": br.lit("2L"), "rightMargin": br.lit("2L")}, "selector": {"id": sel}}
                            for sel in ("default", "hover", "selected", "disabled")],
                   "layout": [{"properties": {"cellPadding": br.lit("6L")}}]},
          vcos=br.vco(alt="Navegación entre las nueve pestañas de la presentación."))
    return p


PAGES = [
    ("q1", "Portada", "HTML Portada", "Portada: título de la charla, ponente, fecha del evento, objetivos y agenda."),
    ("q2", "¿Qué es?", "HTML Capas", "Qué es un design system y sus cuatro capas: tokens, tema, presets y reglas."),
    ("q3", "¿Por qué?", "HTML Problema", "El problema: cada desarrollador tiene su visión y un cambio rápido de color se repite en todos los informes."),
    ("q4", "¿Qué gano?", "HTML Beneficios", "Seis beneficios: imagen corporativa, accesibilidad, tiempo, cambios rápidos, coherencia y mantenimiento."),
    ("q5", "El limpiador", "HTML Limpiador", "El limpiador, un fichero de Python: cinco pasos y un antes y después."),
    ("q6", "¿Cómo se creó?", "HTML Flujo", "Archivo de la marca, build y cuatro salidas; qué controla el tema y qué controla fx; apoyo de Claude."),
    ("q7", "Decisiones", "HTML Decisiones", "Seis decisiones de diseño, con accesibilidad visual y la elección conjunta de color y tipografía."),
    ("q8", "Demo en vivo", "HTML Pasos", "Siete pasos de la demo, del reporte desordenado al reporte limpio, y la paleta de la marca."),
    ("q9", "Cierre", "HTML Cierre", "Cinco acciones para empezar, comparación sin y con sistema, y preguntas."),
]


def pages():
    out = []
    for key, name, measure, alt in PAGES:
        p = frame(key, name)
        html(p, "contenido", br.region(1, 2, 13, 13), measure, alt)
        out.append(p)
    return out


def main():
    pgs = pages()
    pages_dir = DEF / "pages"
    if pages_dir.exists():
        shutil.rmtree(pages_dir)
    for pg in pgs:
        br.write_json(pages_dir / pg.id / "page.json", {
            "$schema": br.PAGE_SCHEMA, "name": pg.id, "displayName": pg.display,
            "displayOption": "FitToPage", "height": br.H, "width": br.W})
        for v in pg.visuals:
            br.write_json(pages_dir / pg.id / "visuals" / v["name"] / "visual.json", v)
    br.write_json(pages_dir / "pages.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
        "pageOrder": [pg.id for pg in pgs], "activePageName": pgs[0].id})

    res = REPORT / "StaticResources/RegisteredResources"
    if res.exists():
        shutil.rmtree(res)
    res.mkdir(parents=True)
    shutil.copy(br.THEME_SRC, res / THEME_FILE)
    rp = DEF / "report.json"
    rep = json.loads(rp.read_text())
    rep["themeCollection"]["customTheme"] = {
        "name": THEME_FILE,
        "reportVersionAtImport": {"visual": "2.11.0", "report": "3.4.0", "page": "2.3.1"},
        "type": "RegisteredResources"}
    pk = [x for x in rep["resourcePackages"] if x["name"] != "RegisteredResources"]
    pk.append({"name": "RegisteredResources", "type": "RegisteredResources",
               "items": [{"name": THEME_FILE, "path": THEME_FILE, "type": "CustomTheme"}]})
    rep["resourcePackages"] = pk
    rep["publicCustomVisuals"] = [HTML_TYPE]
    br.write_json(rp, rep)
    print(f"OK: {len(pgs)} paginas, {sum(len(p.visuals) for p in pgs)} visuales")


if __name__ == "__main__":
    main()
