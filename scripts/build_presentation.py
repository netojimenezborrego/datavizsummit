#!/usr/bin/env python3
"""Genera el reporte de presentacion (reports/presentation/AcmeSegurosPresentacion.Report).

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
REPORT = ROOT / "reports/presentation/AcmeSegurosPresentacion.Report"
DEF = REPORT / "definition"
THEME_FILE = br.THEME_FILE

HTML_TYPE = "htmlContent443BE3AD55E043BF878BED274D3A6865"   # confirmado con el report.json de Desktop
HTML_ROLE = "content"   # confirmado con el visual.json guardado por Desktop


def html(page, vid, rect, measure, alt):
    page.add(vid, rect, {"visualType": HTML_TYPE},
             query={"queryState": {HTML_ROLE: {"projections": [br.proj("meas", "Presentacion", measure)]}}},
             objects={"compatibility": [{"properties": {"legacyRendering": br.lit("false")}}]},
             vcos=br.vco(alt=alt))


def tiles(page, vid, rect, table, alt):
    page.add(vid, rect, {"visualType": "advancedSlicerVisual"},
             query={"queryState": {"Values": {"projections": [br.proj("col", table, "Titulo")]}}},
             vcos=br.vco(alt=alt, padding=8))


def frame(key, display, title):
    p = br.Page(key, display, title)
    br.textbox(p, "page_title", br.region(1, 1, 5, 2), title, size="22px", bold=True)
    p.add("page_nav", br.region(5, 1, 13, 2), {"visualType": "pageNavigator"},
          vcos=br.vco(alt="Navegación entre las ocho pestañas de la presentación."))
    return p


def pages():
    r = br.region
    out = []

    p = frame("q1", "Portada", "Design Systems en Power BI")
    html(p, "hero", r(1, 2, 13, 13), "HTML Portada",
         "Portada: mismos datos, dos reportes; uno se mantiene solo. Tres promesas y el temario de la charla.")
    out.append(p)

    p = frame("q2", "Qué es", "¿Qué es un sistema de diseño?")
    html(p, "definicion", r(1, 2, 13, 5), "HTML Definicion",
         "Definición: decisiones de aspecto que se toman una vez y cada reporte hereda.")
    tiles(p, "capas_sel", r(1, 5, 13, 6), "Capas", "Selector de capa: tokens, tema, presets o reglas.")
    html(p, "capas", r(1, 6, 13, 13), "HTML Capas",
         "Explicación de la capa elegida del sistema de diseño, qué pasa sin ella y un ejemplo.")
    out.append(p)

    p = frame("q3", "Por qué importa", "¿Por qué importa?")
    html(p, "beneficios", r(1, 2, 13, 13), "HTML Beneficios",
         "Cuatro beneficios (mantenimiento, coherencia, accesibilidad y velocidad), cada uno con y sin sistema.")
    out.append(p)

    p = frame("q4", "El limpiador", "¿Cómo se rescata un reporte?")
    html(p, "limpiador_intro", r(1, 2, 13, 4), "HTML LimpiadorIntro",
         "Qué hace el limpiador: quita el formato manual que el tema ya da.")
    tiles(p, "limpiador_sel", r(1, 4, 13, 5), "Limpiador", "Selector del paso del limpiador.")
    html(p, "limpiador", r(1, 5, 13, 10), "HTML Limpiador",
         "Paso elegido del limpiador, con un antes y un después de la propiedad afectada.")
    html(p, "modos", r(1, 10, 13, 13), "HTML Modos",
         "Tres modos de uso del limpiador: ensayo, copia y escritura.")
    out.append(p)

    p = frame("q5", "Cómo se creó", "¿Cómo se creó el mío?")
    html(p, "flujo", r(1, 2, 13, 13), "HTML Flujo",
         "Flujo: archivo de marca, build y cuatro salidas; cifras del sistema y tres tipos de token con una muestra de color cada uno.")
    out.append(p)

    p = frame("q6", "Decisiones", "¿Qué tuve en cuenta?")
    tiles(p, "decisiones_sel", r(1, 2, 13, 3), "Decisiones", "Selector de decisión de diseño.")
    html(p, "decisiones", r(1, 3, 13, 13), "HTML Decisiones",
         "Decisión de diseño elegida: en qué consiste, por qué la tomé y qué me costó.")
    out.append(p)

    p = frame("q7", "Demo en vivo", "Demo en vivo")
    tiles(p, "pasos_sel", r(1, 2, 13, 3), "Pasos", "Selector del paso de la demo.")
    html(p, "pasos", r(1, 3, 13, 10), "HTML Pasos", "Paso elegido de la demo con su comando y lo que se verá.")
    html(p, "paleta", r(1, 10, 13, 13), "HTML Paleta",
         "Paleta de la marca: seis muestras de color con su código.")
    out.append(p)

    p = frame("q8", "Cierre", "¿Qué me llevo?")
    html(p, "checklist", r(1, 2, 13, 9), "HTML Checklist", "Cinco acciones para empezar mañana, cada una con su razón.")
    html(p, "contraste", r(1, 9, 13, 13), "HTML Contraste",
         "Comparación final: un reporte sin sistema frente a uno con sistema. Decide una vez, hereda siempre.")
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
