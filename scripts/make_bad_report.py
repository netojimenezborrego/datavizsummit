#!/usr/bin/env python3
"""Genera el reporte "mal diseñado" (datavizsummit/malo/AcmeSegurosMalo.Report) a partir
del reporte bien organizado (datavizsummit/bueno).

Mismas paginas, mismos visuales y mismos campos; cambia SOLO la forma:
  - sin tema del Design System (solo el tema base)
  - colores azules distintos escritos a mano en cada visual (sin enlaces fx)
  - tipografias, tamanos y negritas mezclados
  - titulos, bordes y fondos inconsistentes
  - posiciones desalineadas, sin alt text, sin presets
Lleva una copia propia del modelo (AcmeSegurosMalo.SemanticModel).
Es determinista (semilla fija): el limpiador (clean.py) siempre ve lo mismo.

Uso:  python3 scripts/make_bad_report.py     (tras scripts/build_report.py)
"""
import copy
import json
import random
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOOD = ROOT / "datavizsummit/bueno/AcmeSeguros.Report/definition"
BAD = ROOT / "datavizsummit/malo/AcmeSegurosMalo.Report/definition"

rng = random.Random(7)
FONTS = ["Arial", "Calibri", "Verdana", "Times New Roman", "Comic Sans MS", "Georgia",
         "Segoe UI", "Tahoma", "Courier New"]
# nueve "azules corporativos" casi iguales: el sintoma tipico de no tener sistema
BLUES = ["#1F3A5F", "#1E3C72", "#2A5298", "#255FA8", "#1F4E79", "#2E75B6", "#2F5597",
         "#3465A4", "#1B4F8F", "#0F4C81"]
OTHERS = ["#C00000", "#00B050", "#FFC000", "#7030A0", "#ED7D31", "#70AD47", "#5B9BD5"]
LIGHTS = ["#F2F6FA", "#EEF3F8", "#FAFAFA", "#E8EEF5", "#FFFFFF", "#F7F2E8"]


def q(v):
    return {"expr": {"Literal": {"Value": f"'{v}'"}}}


def n(v):
    return {"expr": {"Literal": {"Value": f"{v}D"}}}


def b(v):
    return {"expr": {"Literal": {"Value": "true" if v else "false"}}}


def fill(hexv):
    return {"solid": {"color": {"expr": {"Literal": {"Value": f"'{hexv}'"}}}}}


def blue():
    return rng.choice(BLUES)


def font():
    return rng.choice(FONTS)


def size(lo=9, hi=18):
    return rng.randint(lo, hi)


def jitter(pos, big=False):
    d = 22 if big else 12
    pos["x"] = max(0, pos["x"] + rng.randint(-d, d))
    pos["y"] = max(0, pos["y"] + rng.randint(-d, d))
    pos["width"] = max(120, pos["width"] + rng.randint(-d * 2, d * 2))
    pos["height"] = max(48, pos["height"] + rng.randint(-d * 2, d * 2))


def text_props(prefix_font="fontFamily", prefix_size="fontSize", color=None):
    return {prefix_font: q(font()), prefix_size: n(size()),
            "bold": b(rng.random() < .5), "italic": b(rng.random() < .15),
            "fontColor" if color is None else color: fill(rng.choice(BLUES + OTHERS[:2]))}


def messy_title(vc):
    """Titulo con tipografia/alineacion propias, o sin titulo."""
    if rng.random() < .25:
        vc.pop("title", None)
        return
    t = vc.setdefault("title", [{"properties": {}}])
    t[0]["properties"].update({
        "show": b(True), "fontFamily": q(font()), "fontSize": n(size(10, 20)),
        "bold": b(rng.random() < .5), "fontColor": fill(rng.choice(BLUES + OTHERS[:3])),
        "alignment": q(rng.choice(["left", "center", "right"]))})


def messy_container(vc):
    if rng.random() < .6:
        vc["border"] = [{"properties": {
            "show": b(True), "color": fill(rng.choice(BLUES + OTHERS)),
            "radius": n(rng.choice([0, 4, 8, 16])), "width": n(rng.choice([1, 2, 3]))}}]
    if rng.random() < .45:
        vc["background"] = [{"properties": {
            "show": b(True), "color": fill(rng.choice(LIGHTS)),
            "transparency": n(rng.choice([0, 0, 10, 30]))}}]
    if rng.random() < .3:
        vc["dropShadow"] = [{"properties": {"show": b(True)}}]


def no_fx(node):
    """Quita los enlaces fx: cada color ligado a una medida pasa a un hex escrito a mano,
    y desaparece el formato condicional por columna (selector con metadata)."""
    if isinstance(node, dict):
        c = node.get("solid", {}).get("color") if isinstance(node.get("solid"), dict) else None
        if isinstance(c, dict) and "Measure" in c.get("expr", {}):
            node["solid"]["color"] = {"expr": {"Literal": {"Value": f"'{rng.choice(BLUES + OTHERS)}'"}}}
        for k, val in list(node.items()):
            if k == "values" and isinstance(val, list):
                node[k] = [e for e in val if "metadata" not in e.get("selector", {})]
            no_fx(node[k])
    elif isinstance(node, list):
        for x in node:
            no_fx(x)


def plain_names(node):
    """Sin nombres para mostrar: ejes y encabezados con el nombre tecnico del campo."""
    if isinstance(node, dict):
        node.pop("displayName", None)
        for val in node.values():
            plain_names(val)
    elif isinstance(node, list):
        for x in node:
            plain_names(x)


def scatter_visual(v):
    vt = v["visual"]["visualType"]
    vis = v["visual"]
    no_fx(vis)
    plain_names(vis.get("query", {}))
    vc = vis.setdefault("visualContainerObjects", {})
    for k in ("stylePreset", "general"):  # sin preset y sin texto alternativo
        vc.pop(k, None)
    objs = vis.setdefault("objects", {})

    if vt == "cardVisual":
        objs["value"] = [{"properties": {
            "fontColor": fill(blue()), "fontSize": n(size(18, 34)), "fontFamily": q(font()),
            "bold": b(rng.random() < .5)}, "selector": {"id": "default"}}]
        objs["label"] = [{"properties": {
            "fontColor": fill(rng.choice(["#7F7F7F", "#404040", "#000000"])),
            "fontSize": n(size(9, 14)), "fontFamily": q(font())},
            "selector": {"id": "default"}}]
        objs["accentBar"] = [{"properties": {"show": b(rng.random() < .6), "color": fill(blue())},
                              "selector": {"id": "default"}}]
        objs["outline"] = [{"properties": {"show": b(rng.random() < .5),
                                           "lineColor": fill(rng.choice(BLUES + OTHERS))},
                            "selector": {"id": "default"}}]
    elif vt in ("lineChart", "barChart", "columnChart"):
        c = blue()
        objs["dataPoint"] = [{"properties": {"defaultColor": fill(c)}}]
        if vt == "lineChart":
            objs["lineStyles"] = [{"properties": {
                "strokeColor": fill(c), "strokeWidth": n(rng.choice([1, 2, 3, 5]))}}]
        objs["categoryAxis"] = [{"properties": {
            "fontFamily": q(font()), "fontSize": n(size(8, 14)), "labelColor": fill(blue()),
            "gridlineShow": b(rng.random() < .5)}}]
        objs["valueAxis"] = [{"properties": {
            "fontFamily": q(font()), "fontSize": n(size(8, 14)),
            "labelColor": fill(rng.choice(BLUES + ["#000000", "#808080"])),
            "gridlineColor": fill(rng.choice(["#D9D9D9", "#BFBFBF", "#E7E6E6", "#C6D0E0"]))}}]
        objs["labels"] = [{"properties": {
            "show": b(rng.random() < .6), "fontFamily": q(font()), "fontSize": n(size(8, 13)),
            "color": fill(rng.choice(BLUES + OTHERS[:2]))}}]
    elif vt in ("tableEx", "pivotTable"):
        objs["columnHeaders"] = [{"properties": {
            "fontFamily": q(font()), "fontSize": n(size(10, 14)), "bold": b(rng.random() < .6),
            "fontColor": fill(rng.choice(["#FFFFFF", "#000000", "#FFFF00"])),
            "backColor": fill(blue()),
            "autoSizeColumnWidth": b(True), "columnAdjustment": q("growToFit")}}]
        values = {"fontFamily": q(font()), "fontSize": n(size(9, 14)),
                  "fontColor": fill(rng.choice(["#000000", "#333333", "#1F3A5F"])),
                  "backColorPrimary": fill(rng.choice(LIGHTS)),
                  "backColorSecondary": fill(rng.choice(LIGHTS))}
        existing = objs.get("values", [])
        objs["values"] = [{"properties": values}] + existing
        if vt == "tableEx":
            objs["grid"] = [{"properties": {
                "gridHorizontal": b(True), "gridHorizontalColor": fill(rng.choice(BLUES + OTHERS[:1])),
                "rowPadding": n(rng.choice([1, 3, 8]))}}]
    elif vt == "slicer":
        objs["header"] = [{"properties": {
            **objs.get("header", [{"properties": {}}])[0]["properties"],
            "fontFamily": q(font()), "textSize": n(size(9, 14)), "bold": b(rng.random() < .5),
            "fontColor": fill(blue()), "background": fill(rng.choice(LIGHTS))}}]
        objs["items"] = [{"properties": {
            "fontFamily": q(font()), "textSize": n(size(9, 13)),
            "fontColor": fill(rng.choice(["#000000", "#404040"] + BLUES))}}]
    elif vt == "pageNavigator":
        objs["text"] = [{"properties": {"fontFamily": q(font()), "fontSize": n(size(10, 16)),
                                        "fontColor": fill(blue())}, "selector": {"id": "default"}},
                        {"properties": {"fontColor": fill("#FFFFFF")}, "selector": {"id": "selected"}}]
        objs["fill"] = [{"properties": {"fillColor": fill(rng.choice(LIGHTS))},
                         "selector": {"id": "default"}},
                        {"properties": {"fillColor": fill(blue())}, "selector": {"id": "selected"}}]
    elif vt == "textbox":
        for para in objs["general"][0]["properties"]["paragraphs"]:
            for run in para["textRuns"]:
                run["textStyle"] = {
                    "fontFamily": rng.choice(FONTS), "fontSize": f"{rng.randint(14, 30)}px",
                    "fontWeight": rng.choice(["bold", "normal"]),
                    "color": rng.choice(BLUES + OTHERS[:2])}
            para["horizontalTextAlignment"] = rng.choice(["left", "center", "right"])

    if vt not in ("textbox", "pageNavigator"):
        messy_title(vc)
    messy_container(vc)
    if not objs:
        vis.pop("objects", None)
    if not vc:
        vis.pop("visualContainerObjects", None)


def main():
    if (BAD / "pages").exists():
        shutil.rmtree(BAD / "pages")
    shutil.copytree(GOOD / "pages", BAD / "pages")
    bg_cycle = iter(LIGHTS)
    for page_json in sorted((BAD / "pages").glob("*/page.json")):
        page = json.loads(page_json.read_text())
        page["objects"] = {"background": [{"properties": {
            "color": fill(next(bg_cycle)), "transparency": n(0)}}]}
        page_json.write_text(json.dumps(page, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        for vf in sorted(page_json.parent.glob("visuals/*/visual.json")):
            v = json.loads(vf.read_text())
            v = copy.deepcopy(v)
            scatter_visual(v)
            big = v["visual"]["visualType"] not in ("slicer", "pageNavigator", "textbox")
            jitter(v["position"], big)
            vf.write_text(json.dumps(v, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # report.json: sin tema personalizado, sin recursos registrados
    rp = BAD / "report.json"
    rep = json.loads(rp.read_text())
    rep["themeCollection"].pop("customTheme", None)
    rep["resourcePackages"] = [p for p in rep["resourcePackages"] if p["name"] != "RegisteredResources"]
    rp.write_text(json.dumps(rep, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # paginas: mismo orden y mismos ids que el reporte bueno (ids propios del reporte malo)
    shutil.copy(GOOD / "pages/pages.json", BAD / "pages/pages.json")
    # el scaffold crea una pagina inicial que ya no existe en pages.json: se elimina
    keep = set(json.loads((BAD / "pages/pages.json").read_text())["pageOrder"])
    for d in (BAD / "pages").iterdir():
        if d.is_dir() and d.name not in keep:
            shutil.rmtree(d)
    # modelo propio: Fabric Git no resuelve byPath hacia otra carpeta (error de dependencia)
    import uuid
    src = ROOT / "datavizsummit/bueno/AcmeSeguros.SemanticModel"
    dst = ROOT / "datavizsummit/malo/AcmeSegurosMalo.SemanticModel"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    plat = json.loads((dst / ".platform").read_text())
    plat["metadata"]["displayName"] = "AcmeSegurosMalo"
    plat["config"]["logicalId"] = str(uuid.uuid5(uuid.NAMESPACE_URL, "datavizsummit/AcmeSegurosMalo.SemanticModel"))
    (dst / ".platform").write_text(json.dumps(plat, indent=2) + "\n", encoding="utf-8")
    pbir = BAD.parent / "definition.pbir"
    d = json.loads(pbir.read_text())
    d["datasetReference"]["byPath"]["path"] = "../AcmeSegurosMalo.SemanticModel"
    pbir.write_text(json.dumps(d, indent=2) + "\n", encoding="utf-8")
    print("OK: reporte malo generado")


if __name__ == "__main__":
    main()
