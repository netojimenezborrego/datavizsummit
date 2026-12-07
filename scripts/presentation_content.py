"""Contenido y medidas HTML de la presentacion (reporte "Acme Seguros - Presentacion").

Lo usa scripts/build_model.py para añadir al modelo AcmeSeguros:
  - cuatro tablas incrustadas que alimentan las segmentaciones: Capas, Limpiador,
    Decisiones y Pasos
  - la tabla de medidas `Presentacion` con una medida HTML por bloque

Los colores salen de los tokens del Design System (design-system/out/acme) y se fijan
al generar el modelo: la presentacion no depende de Tokens ni del Lakehouse.
"""

# --------------------------------------------------------------- contenido
CAPAS = [
    (1, "Tokens",
     "Son las decisiones básicas con nombre: tres colores de marca y una tipografía. De ahí salen "
     "decenas de tonos derivados. Nadie escribe un hexadecimal a mano.",
     "seed.brand.primary → color de marca"),
    (2, "Tema",
     "Es el archivo que Power BI lee para pintar todo por defecto: textos, ejes, tablas, "
     "segmentaciones. Un reporte nuevo ya nace con la marca.",
     "Main_Theme.json"),
    (3, "Presets",
     "Combinaciones con nombre para cada componente: una tarjeta KPI, una tabla cómoda o densa. "
     "Se eligen en el visual, no se dibujan.",
     "DVF KPI Primary · DVF Comfortable"),
    (4, "Reglas",
     "Lo que un archivo no puede fijar: contraste mínimo, qué color significa qué y qué se "
     "valida antes de publicar.",
     "Contraste AA · rojo solo para lo negativo"),
]

LIMPIADOR = [
    (1, "Lee el tema",
     "Primero mira qué define ya el tema de la marca: colores, fuentes, tamaños. Eso es lo que "
     "el reporte va a heredar.",
     "Tema de la marca", "Segoe UI · azul marino · tamaños del tema"),
    (2, "Recorre cada visual",
     "Abre cada página y cada visual y anota qué formato tiene escrito a mano: color, fuente, "
     "tamaño, bordes.",
     "Cada visual con su propio estilo", "Lista de lo escrito a mano"),
    (3, "Quita lo que el tema ya da",
     "Si una propiedad escrita a mano pide algo que el tema ya resuelve, la borra y el visual "
     "hereda.",
     "fontFamily: Verdana · color: #2A5298", "(hereda del tema)"),
    (4, "Respeta lo que no se toca",
     "Los colores enlazados por fx y los cuadros de texto se quedan. Los colores de serie también, "
     "salvo que lo pidas con --series. Excluyes tipos u objetos con --keep-type y --keep-object.",
     "fx · cuadros de texto · series", "Intactos"),
    (5, "Te cuenta antes de tocar",
     "Por defecto es un ensayo: solo informa. Con --out guarda una copia limpia y con --write "
     "modifica el reporte. Al final lista lo que sigue escrito a mano para que lo revises.",
     "Ensayo (por defecto)", "--out copia · --write en sitio"),
]

DECISIONES = [
    (1, "Contraste AA",
     "El generador valida el contraste entre texto y superficie antes de entregar nada. "
     "Si no llega a AA, no hay tema."),
    (2, "Color con significado",
     "Un color por medida en todo el reporte: verde azulado es positivo y rojo apagado es "
     "negativo. Nunca rojo sobre rojo ni información solo por color."),
    (3, "Dos rutas",
     "Lo enlazado por fx cambia al refrescar el modelo. Todo lo demás cambia al aplicar el tema. "
     "Entenderlo evita reportes a medias."),
    (4, "Presets propios",
     "Llevan el prefijo DVF para no chocar con los de Fluent. Tarjetas, tablas, matrices y "
     "botones salen de ahí."),
    (5, "Los límites",
     "Los degradados de la matriz y el texto de los cuadros de texto no los alcanza ningún tema. "
     "Prefiero decirlo que esconderlo."),
]

PASOS = [
    (1, "Cambio el color",
     "Edito una línea del archivo de la marca.", "clients/acme.yaml → primary"),
    (2, "Genero todo",
     "Un comando produce el tema, el Excel, las medidas y la documentación, y valida el contraste.",
     "python build.py --client acme"),
    (3, "Subo el Excel",
     "Reemplazo Tokens.xlsx en el Lakehouse y refresco el modelo. Cambia lo enlazado por fx.",
     "Lakehouse → Files → Tokens.xlsx"),
    (4, "Aplico el tema",
     "Lo instalo en el reporte, hago commit y sincronizo. Cambia todo lo demás.",
     "python build.py --client acme --apply ../reports/good"),
    (5, "Limpio el reporte malo",
     "Primero en ensayo para ver qué quitaría; después, a una copia.",
     "python clean.py --client acme --report ../reports/bad"),
]

TABLES = {
    "Capas": (["Orden", "Titulo", "Texto", "Ejemplo"], CAPAS),
    "Limpiador": (["Orden", "Titulo", "Texto", "Antes", "Despues"], LIMPIADOR),
    "Decisiones": (["Orden", "Titulo", "Texto"], DECISIONES),
    "Pasos": (["Orden", "Titulo", "Texto", "Comando"], PASOS),
}


# -------------------------------------------------------------- DAX helpers
class E(str):
    """Expresion DAX (se concatena tal cual); las str normales son HTML literal."""


def s(text):
    return '"' + text.replace('"', '""') + '"'


def dax(parts):
    out = []
    for p in parts:
        out.append(str(p) if isinstance(p, E) else s(p))
    return " &\n\t\t\t".join(out)


PALETTE = {}


def load_palette(tokens_measures, tokens_xlsx):
    """Lee los colores de design-system/out/acme (mismos tokens que Tokens.xlsx) y los fija."""
    import re
    import openpyxl
    ids = dict(re.findall(r"measure '_Color ([^']+)' = LOOKUPVALUE\(Tokens\[value\], Tokens\[token_id\], \"([^\"]+)\"\)",
                          open(tokens_measures, encoding="utf-8").read()))
    ws = openpyxl.load_workbook(tokens_xlsx)["Tokens_Import"]
    values = {r[0]: r[2] for r in list(ws.iter_rows(values_only=True))[1:]}
    PALETTE.clear()
    PALETTE.update({name: values[tid] for name, tid in ids.items()})


def C(name):
    return PALETTE[name]


CSS_COLORS = {"P": "Seed Brand Primary", "AC": "Seed Brand Accent", "HL": "Seed Brand Highlight",
              "TB": "Text Body", "TM": "Text Muted", "SS": "Surface Subtle", "OB": "Text OnBrand",
              "BS": "Border Subtle", "PO": "Sentiment Positive Base", "NE": "Sentiment Negative Base"}

CSS = """<style>
.d{font-family:'Segoe UI',Arial,sans-serif;color:{TB};line-height:1.35;box-sizing:border-box;padding:8px 12px}
.k{font-size:16px;letter-spacing:.14em;text-transform:uppercase;color:{AC};font-weight:700}
.h1{font-size:68px;line-height:1.05;font-weight:700;color:{P};margin:14px 0}
.h2{font-size:36px;font-weight:700;color:{P};margin:6px 0 12px}
.sub{font-size:28px;color:{TB};margin:6px 0 24px}
.row{display:flex;gap:20px}
.card{flex:1;background:{SS};border-left:6px solid {AC};border-radius:8px;padding:18px 22px;animation:up .7s ease both}
.card b{display:block;font-size:26px;color:{P};margin-bottom:6px}
.card span{font-size:21px;color:{TB}}
.it{padding:14px 18px;border-radius:8px;margin-bottom:10px;font-size:25px;color:{TB};background:{SS}}
.it.on{background:{P};color:{OB};font-weight:600}
.det{background:{SS};border-radius:10px;padding:26px 30px;flex:2;animation:up .5s ease both}
.det p{font-size:25px;margin:8px 0 14px}
.code{font-family:Consolas,monospace;font-size:21px;background:{P};color:{OB};padding:10px 14px;border-radius:6px;display:inline-block;margin-top:6px}
.ba{display:flex;gap:16px;margin-top:10px}
.ba div{flex:1;border-radius:8px;padding:12px 16px;font-size:21px}
.bef{background:#FFFFFF;border:2px dashed {NE}}
.aft{background:#FFFFFF;border:2px solid {PO}}
.lab{display:block;font-size:15px;text-transform:uppercase;letter-spacing:.1em;font-weight:700;margin-bottom:4px}
.sw{height:96px;border-radius:10px;border:1px solid {BS};animation:up .8s ease both}
.cap{font-size:19px;margin-top:6px;color:{TB}}
.cap i{font-style:normal;font-family:Consolas,monospace;color:{TM}}
.bar{height:14px;border-radius:7px;margin:6px 0 16px;animation:grow 1.6s ease both}
.arrow{align-self:center;font-size:44px;color:{AC}}
.big{font-size:30px;font-weight:700;color:{P}}
.n{display:inline-block;width:44px;height:44px;line-height:44px;text-align:center;border-radius:22px;background:{P};color:{OB};font-weight:700;font-size:24px;margin-right:14px}
.ck{display:flex;align-items:center;background:{SS};border-radius:8px;padding:14px 18px;margin-bottom:12px;font-size:27px;animation:up .7s ease both}
@keyframes up{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
@keyframes grow{from{width:0}}
</style>"""


def css_measure():
    expr = CSS.replace("\n", "")
    parts = []
    i = 0
    import re
    for m in re.finditer(r"\{([A-Z]+)\}", expr):
        parts.append(expr[i:m.start()])
        parts.append(C(CSS_COLORS[m.group(1)]))
        i = m.end()
    parts.append(expr[i:])
    return dax(parts)


# ------------------------------------------------------- medidas por bloque
def wrap(*inner):
    return dax([E("[_Css]"), "<div class='d'>", *inner, "</div>"])


def selector_block(table, title, kind_row, detail_extra):
    """Lista a la izquierda + detalle de la fila elegida a la derecha."""
    sel = "VAR sel = SELECTEDVALUE ( %s[Orden], 1 )\n\t\t\t" % table
    lista = ("VAR lista = CONCATENATEX ( ALL ( %s ), \"<div class='it\" & IF ( %s[Orden] = sel, \" on\", \"\" ) & \"'>\" "
             "& %s[Orden] & \". \" & %s[Titulo] & \"</div>\", \"\", %s[Orden] )\n\t\t\t" % ((table,) * 5))
    look = lambda col: "LOOKUPVALUE ( %s[%s], %s[Orden], sel )" % (table, col, table)
    detail = ["<div class='row'><div style='flex:1'>", E("lista"), "</div><div class='det'>",
              "<div class='h2'>", E(look("Titulo")), "</div><p>", E(look("Texto")), "</p>"]
    detail += detail_extra(look)
    detail += ["</div></div>"]
    return sel + lista + "RETURN\n\t\t\t" + wrap(*detail)


def swatch(name, label):
    return ["<div style='flex:1'><div class='sw' style='background:", C(name), "'></div><div class='cap'>",
            label, " <i>", C(name), "</i></div></div>"]


def measures():
    M = {}
    # 1 Portada
    M["HTML Portada"] = wrap(
        "<div class='k'>Charla · Design Systems en Power BI</div>",
        "<div class='h1'>Mismos datos.<br>Dos reportes.<br>Uno se mantiene solo.</div>",
        "<div class='sub'>La idea es simple: decidir una vez cómo se ve todo y que el reporte lo herede.</div>",
        "<div class='bar' style='width:62%;background:", C("Seed Brand Primary"), "'></div>",
        "<div class='bar' style='width:44%;background:", C("Seed Brand Accent"), "'></div>",
        "<div class='bar' style='width:28%;background:", C("Seed Brand Highlight"), "'></div>",
        "<div class='row' style='margin-top:26px'>",
        "<div class='card'><b>Qué es</b><span>Un sistema de diseño, sin tecnicismos</span></div>",
        "<div class='card'><b>Cómo rescatar</b><span>Un reporte que ya está desordenado</span></div>",
        "<div class='card'><b>Cómo funciona el mío</b><span>Una fuente, un build, todo el reporte</span></div>",
        "</div>")
    # 2 Qué es (capas)
    M["HTML Capas"] = selector_block(
        "Capas", "", None,
        lambda look: ["<div class='code'>", E(look("Ejemplo")), "</div>"])
    # 3 Por qué importa
    M["HTML Beneficios"] = wrap(
        "<div class='k'>Por qué importa · sin sistema, cada cambio se paga muchas veces</div>",
        "<div class='row' style='margin-top:10px'>",
        "<div class='card'><b>Mantenimiento</b><span>Cambiar la marca es cambiar un archivo, "
        "no tocar visual por visual.</span></div>",
        "<div class='card'><b>Coherencia</b><span>Lo mismo se ve igual en todas las "
        "páginas y reportes.</span></div>",
        "<div class='card'><b>Accesibilidad</b><span>El contraste se valida una vez, "
        "no visual por visual.</span></div>",
        "<div class='card'><b>Velocidad</b><span>Un reporte nuevo nace con el aspecto "
        "correcto.</span></div>",
        "</div>")
    # 3 El limpiador
    M["HTML Limpiador"] = selector_block(
        "Limpiador", "", None,
        lambda look: ["<div class='ba'><div class='bef'><span class='lab'>Antes</span>", E(look("Antes")),
                      "</div><div class='arrow'>→</div><div class='aft'><span class='lab'>Después</span>",
                      E(look("Despues")), "</div></div>"])
    # 4 Cómo se creó
    M["HTML Flujo"] = wrap(
        "<div class='k'>Cómo se creó el mío</div>",
        "<div class='h2'>Una fuente produce todo</div>",
        "<div class='row'>",
        "<div class='card' style='flex:1.2'><b>El archivo de la marca</b><span>Tres colores, una tipografía y "
        "una superficie. Nada más.</span><div class='code'>primary · accent · highlight</div></div>",
        "<div class='arrow'>→</div>",
        "<div class='card' style='flex:1.2'><b>El build</b><span>Deriva los tonos, valida el contraste y "
        "genera los artefactos.</span><div class='code'>python build.py</div></div>",
        "<div class='arrow'>→</div>",
        "<div class='card' style='flex:2'><b>Cuatro salidas</b><span>Tema para Power BI · Excel de tokens · "
        "medidas DAX de color · documentación.</span></div></div>",
        "<div class='h2' style='margin-top:30px'>Tres niveles de token</div>",
        "<div class='row'>",
        *swatch("Seed Brand Primary", "Semilla: la decisión"),
        "<div class='arrow'>→</div>",
        *swatch("Accent 500", "Derivado: el tono calculado"),
        "<div class='arrow'>→</div>",
        *swatch("Sentiment Negative Base", "Semántico: lo que significa"),
        "</div>")
    # 5 Qué tuve en cuenta
    M["HTML Decisiones"] = selector_block("Decisiones", "", None, lambda look: [])
    # 6 Demo: paleta y pasos
    M["HTML Paleta"] = wrap(
        "<div class='k'>La paleta de la marca</div>",
        "<div class='row'>", *swatch("Seed Brand Primary", "Primario"),
        *swatch("Seed Brand Accent", "Acento"), *swatch("Seed Brand Highlight", "Resaltado"), "</div>",
        "<div class='row' style='margin-top:14px'>", *swatch("Sentiment Positive Base", "Positivo"),
        *swatch("Sentiment Negative Base", "Negativo"), *swatch("Sentiment Warning Base", "Aviso"), "</div>")
    M["HTML Pasos"] = selector_block(
        "Pasos", "", None, lambda look: ["<div class='code'>", E(look("Comando")), "</div>"])
    # 7 Qué llevarse
    items = ["Elige tres colores y una tipografía.",
             "Define los tokens y genera el tema, no lo dibujes.",
             "Valida el contraste antes de publicar, no después.",
             "Enlaza con medidas lo que tiene significado y deja el resto al tema.",
             "Pasa el limpiador sobre lo que ya tienes."]
    ck = []
    for i, t in enumerate(items, 1):
        ck += ["<div class='ck' style='animation-delay:%.1fs'><span class='n'>%d</span>%s</div>" % (i * 0.15, i, t)]
    M["HTML Checklist"] = wrap("<div class='k'>Qué llevarse</div>",
                               "<div class='h2'>Cinco cosas para empezar mañana</div>", *ck,
                               "<div class='big' style='margin-top:18px'>Decide una vez. Hereda siempre.</div>")
    return M


# ---------------------------------------------------------------- TMDL
def build_tables(h):
    """h = modulo build_model (col, m_table, table_file, partition, q)."""
    out = {}
    for name, (header, rows) in TABLES.items():
        body = ""
        for c in header:
            if c == "Orden":
                body += h.col("Orden", "int64", fmt="0", hidden=True, summarize="none") + "\n"
            else:
                body += h.col(c, "string", sort_by="Orden" if c == "Titulo" else None) + "\n"
        types = ["Int64.Type" if c == "Orden" else "type text" for c in header]
        out[name] = h.table_file(name, "Contenido de la presentación (%s). Datos estáticos incrustados." % name,
                                 body, h.partition(name, h.m_table(header, [list(r) for r in rows], types)))
    expr = ""
    M = {"_Css": css_measure(), **measures()}
    for mname, mexpr in M.items():
        hidden = "\t\tisHidden\n" if mname.startswith("_") else ""
        expr += ("\t/// Bloque HTML de la presentación.\n\tmeasure %s =\n\t\t\t%s\n"
                 "\t\tdisplayFolder: HTML\n%s" % (h.q(mname), mexpr, hidden))
    out["Presentacion"] = h.table_file(
        "Presentacion", "Medidas HTML de la presentación. No contiene datos.",
        expr + "\n" + h.col("Columna", "int64", hidden=True, fmt="0", desc="Placeholder column so the table can exist."),
        h.partition("Presentacion", "\t\t\t\tlet\n\t\t\t\t    Origen = #table(type table [Columna = Int64.Type], {{1}})\n\t\t\t\tin\n\t\t\t\t    Origen\n"))
    return out


TABLE_NAMES = list(TABLES) + ["Presentacion"]
