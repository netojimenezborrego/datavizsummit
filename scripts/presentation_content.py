"""Contenido y medidas HTML de la presentacion (reporte "Acme Seguros - Presentacion").

Cada pestaña es un unico visual HTML Content que rellena toda la pagina. El HTML se
genera aqui y se guarda como medidas DAX de texto en el modelo AcmePresentacion
(tabla `Presentacion`). No hay tablas de datos ni segmentaciones: las descripciones
se muestran todas a la vez y se resaltan con :hover (CSS puro).

Los colores salen de design-system/out/acme (mismos tokens que Tokens.xlsx) y se
fijan al generar: la presentacion no depende de Tokens ni del Lakehouse. El verde
salvia de la portada es el de la plantilla del evento.
"""
import re

SAGE = "#7DB596"          # plantilla The DataViz Factor Expert Summit
TITULO_CHARLA = "Qué es un design system y por qué implementarlo en Power BI"
PONENTE = "Ernesto Jiménez (Neto)"

# --------------------------------------------------------------- contenido
CAPAS = [
    ("Tokens", "Las decisiones con nombre",
     "Tres colores de marca, una tipografía y una escala de tamaños, escritos una sola vez. "
     "De ahí salen, calculados, todos los tonos. Nadie escribe un hexadecimal a mano.",
     "Cada persona elige «su» azul y el reporte acaba con varios azules casi iguales.",
     "seed.brand.primary"),
    ("Tema", "Lo que Power BI lee por defecto",
     "Un archivo JSON que Power BI aplica a todo el reporte: textos, ejes, tablas, segmentaciones. "
     "Un visual nuevo ya nace con la marca puesta.",
     "Cada visual trae los colores de fábrica y hay que repintarlo uno por uno.",
     "Main_Theme.json"),
    ("Presets", "Combinaciones con nombre",
     "Una tarjeta KPI, una tabla cómoda o una densa. Se eligen en el visual, no se dibujan. "
     "Los míos llevan el prefijo DVF.",
     "Dos tablas del mismo reporte con bordes y espacios distintos porque se dibujaron a ojo.",
     "DVF KPI Primary"),
    ("Reglas", "Lo que un archivo no fija",
     "El contraste mínimo, qué color significa qué y qué se revisa antes de publicar. "
     "Se validan, no se recuerdan.",
     "Texto gris claro sobre blanco y un rojo que a veces es «malo» y a veces decoración.",
     "Contraste AA"),
]

BENEFICIOS = [
    ("Mantenimiento", "¿Cuánto cuesta cambiar la marca?",
     "Repinto visual por visual, página por página, reporte por reporte.",
     "Cambio un archivo, genero y todos los reportes lo heredan."),
    ("Coherencia", "¿Se ve igual en todas partes?",
     "Cada autor elige su azul, su fuente y su espaciado. Dos páginas parecen de empresas distintas.",
     "Lo mismo se ve igual en todas las páginas, reportes y autores."),
    ("Accesibilidad", "¿Se puede leer?",
     "El contraste se mira a ojo, si alguien se acuerda, y casi siempre después de publicar.",
     "El contraste se valida una vez, antes de publicar, para todo el sistema."),
    ("Velocidad", "¿Cuánto tarda un reporte nuevo?",
     "Empiezo de cero, copio formato de otro reporte y arrastro sus errores.",
     "El reporte nace con el aspecto correcto y yo me ocupo de los datos."),
]

LIMPIADOR = [
    ("Lee el tema", "Qué hereda el reporte",
     "Abre el tema de la marca y apunta qué define: fuentes, tamaños, colores de ejes y fondos. "
     "Solo se puede quitar lo que el tema ya sabe dar."),
    ("Recorre los visuales", "Página por página",
     "Anota qué formato tiene escrito a mano cada visual: color, fuente, tamaño, bordes. "
     "Solo lee: aún no cambia nada."),
    ("Quita lo que sobra", "Si el tema lo da, el visual hereda",
     "Si una propiedad pide algo que el tema ya resuelve, la borra. "
     "Mañana cambia el tema y el visual cambia con él."),
    ("Respeta lo que no toca", "Hay cosas que se quedan",
     "Lo enlazado con fx, los cuadros de texto y los colores de serie se quedan. "
     "Las excepciones se piden de forma explícita."),
    ("Informa antes de tocar", "Primero un ensayo",
     "Por defecto no escribe nada: cuenta qué quitaría. Si me gusta, guarda una copia al lado. "
     "Y lista lo que sigue escrito a mano."),
]

DECISIONES = [
    ("Accesibilidad visual", "Que se lea, también con deficiencias visuales",
     "Contraste AA (4,5:1) validado antes de entregar; los títulos apuntan a AAA (7:1). El color nunca va solo: "
     "lo acompaña un signo o un texto. El par rojo apagado / verde azulado se distingue con daltonismo y "
     "cada visual lleva texto alternativo.",
     "Porque la marca no puede depender de que alguien se acuerde de revisarlo.",
     "A veces el tono del manual no pasa y el sistema lo oscurece."),
    ("Color con significado", "Un color, un mensaje",
     "Verde azulado es positivo, rojo apagado es negativo y ámbar es aviso, siempre con el mismo tono en "
     "todo el reporte.",
     "Quien ve dos rojos distintos deja de fiarse de los dos.",
     "Renuncio al rojo «bonito» como decoración."),
    ("Dos rutas", "Lo enlazado cambia con el modelo; el resto, con el tema",
     "Las medidas leen el Excel de tokens y cambian al refrescar el modelo. Todo lo demás viene del tema y "
     "cambia al aplicarlo. Las dos salen de la misma fuente.",
     "Porque un tema no controla todo y el formato condicional solo se enlaza con medidas.",
     "Un cambio de color exige dos pasos: si olvido uno, queda a medias."),
    ("Presets propios", "Un nombre en vez de diez propiedades",
     "Tarjetas, tablas, matrices y botones salen de presets con el prefijo DVF, para no chocar con los de Fluent.",
     "Porque un tema fija colores y fuentes, pero no la forma de un componente.",
     "Hay que mantenerlos a la par del tema."),
    ("Los límites", "Lo que ningún tema alcanza",
     "Los degradados de la matriz usan hexadecimales fijos y el texto de los cuadros de texto no lo toca "
     "ni el tema ni el limpiador.",
     "Prefiero decir dónde acaba el sistema que prometer una cobertura total.",
     "Esos dos puntos se revisan a mano cuando cambia la marca."),
]

PASOS = [
    ("Cambio el color", "Una línea del archivo de la marca",
     "Edito el color primario. Es la única decisión que tomo: el resto se calcula.",
     "clients/acme.yaml", "Todavía no cambia nada."),
    ("Genero todo", "Un comando, cuatro salidas",
     "Deriva los tonos, valida el contraste y escribe tema, Excel, medidas y documentación.",
     "python build.py --client acme", "Aparece la carpeta out/acme."),
    ("Subo el Excel", "Cambia lo enlazado por fx",
     "Reemplazo Tokens.xlsx en el Lakehouse y refresco el modelo.",
     "Lakehouse → Files → Tokens.xlsx", "Cambian las barras y los KPI."),
    ("Aplico el tema", "Cambia todo lo demás",
     "Instalo el tema en el reporte, hago commit y Actualizar todo.",
     "build.py --client acme --apply", "Cambian textos, ejes y tablas."),
    ("Limpio el reporte malo", "Del desorden al sistema",
     "Primero ensayo, para ver qué quitaría. Después, a una copia, y comparo los dos.",
     "python clean.py --client acme", "El reporte desordenado adopta la marca."),
]

CIERRE = [
    ("Elige tres colores y una tipografía", "Es lo único que decides a mano."),
    ("Define los tokens y genera el tema", "Un tema dibujado se desactualiza; uno generado se regenera."),
    ("Valida el contraste antes de publicar", "Arreglarlo después cuesta un reporte entero."),
    ("Enlaza con medidas lo que significa algo", "El resto, al tema. Menos enlaces, menos mantenimiento."),
    ("Pasa el limpiador por lo que ya tienes", "No hace falta empezar de cero para tener sistema."),
]

TABLES = {}   # sin tablas de datos: todo el contenido vive en las medidas HTML


# -------------------------------------------------------------- DAX helpers
class E(str):
    """Expresion DAX (se concatena tal cual); las str normales son HTML literal."""


def s(text):
    return '"' + text.replace('"', '""') + '"'


def dax(parts):
    return " &\n\t\t\t".join(str(p) if isinstance(p, E) else s(p) for p in parts)


def chunks(text, n=1200):
    return [text[i:i + n] for i in range(0, len(text), n)]


PALETTE = {}
TIERS = {}


def load_palette(tokens_measures, tokens_xlsx):
    """Lee los colores de design-system/out/acme (mismos tokens que Tokens.xlsx) y los fija."""
    import collections
    import openpyxl
    ids = dict(re.findall(r"measure '_Color ([^']+)' = LOOKUPVALUE\(Tokens\[value\], Tokens\[token_id\], \"([^\"]+)\"\)",
                          open(tokens_measures, encoding="utf-8").read()))
    ws = openpyxl.load_workbook(tokens_xlsx)["Tokens_Import"]
    rows = list(ws.iter_rows(values_only=True))[1:]
    values = {r[0]: r[2] for r in rows}
    PALETTE.clear()
    PALETTE.update({name: values[tid] for name, tid in ids.items()})
    TIERS.clear()
    TIERS.update(collections.Counter(r[3] for r in rows))
    TIERS["_total"] = len(rows)
    TIERS["_medidas"] = len(ids)


def C(name):
    return PALETTE[name]


CSS_COLORS = {"P": "Seed Brand Primary", "AC": "Seed Brand Accent", "HL": "Seed Brand Highlight",
              "TB": "Text Body", "TM": "Text Muted", "SS": "Surface Subtle", "OB": "Text OnBrand",
              "BS": "Border Subtle", "PO": "Sentiment Positive Base", "NE": "Sentiment Negative Base"}

# Unidad u = min(1vw, 1.9vh): todo escala con el tamaño del visual y rellena la pagina.
CSS = """<style>
.d{--u:min(1vw,1.9vh);font-family:'Segoe UI',Arial,sans-serif;color:{TB};line-height:1.3;box-sizing:border-box;
height:100vh;display:flex;flex-direction:column;gap:1.1u;padding:.4u .6u;overflow:hidden}
.cover{background:{SAGE};color:{P};padding:2.4u 3u;justify-content:center;gap:1.6u}
.k{font-size:1.15u;letter-spacing:.14em;text-transform:uppercase;color:{AC};font-weight:700}
.cover .k{color:{P}}
.h1{font-size:4.5u;line-height:1.05;font-weight:800;color:{P};margin:0}
.h2{font-size:3.1u;font-weight:800;color:{P};margin:0}
.lead{font-size:1.65u;margin:0}
.lead b{color:{P}}
.who{font-size:2.2u;font-weight:700;color:{P}}
.tag{font-size:1.5u;font-weight:700;letter-spacing:.12em}
.bars{display:flex;flex-direction:column;gap:.6u;margin-top:.6u}
.bar{height:.9u;border-radius:.45u;animation:grow 1.6s ease both}
.grid{flex:1;min-height:0;display:grid;gap:1.1u}
.g4{grid-template-columns:repeat(4,1fr)}
.g3{grid-template-columns:repeat(3,1fr)}
.g5{grid-template-columns:repeat(5,1fr)}
.g2{grid-template-columns:repeat(2,1fr)}
.g6{grid-template-columns:repeat(6,1fr)}
.s2{grid-column:span 2}.s3{grid-column:span 3}
.card{background:{SS};border-top:.35u solid {AC};border-radius:.6u;padding:1.1u 1.4u;display:flex;flex-direction:column;gap:.5u;
min-height:0;position:relative;transition:transform .2s ease,box-shadow .2s ease,background .2s ease;animation:up .6s ease both}
.card:hover{transform:scale(1.04);z-index:9;background:#FFFFFF;box-shadow:0 1u 2.2u rgba(0,0,0,.28)}
.card h3{font-size:1.9u;font-weight:800;color:{P};margin:0}
.card .q{font-size:1.3u;font-style:italic;color:{TM};margin:0}
.card p{font-size:1.4u;margin:0}
.g6 .card p{font-size:1.28u}.g5 .card p{font-size:1.6u}.g5 .card h3{font-size:2.1u}.g5 .card .q{font-size:1.4u}.g5 .code{font-size:1.05u}
.lab{display:block;font-size:.95u;text-transform:uppercase;letter-spacing:.1em;font-weight:800;color:{AC};margin-bottom:.15u}
.neg .lab{color:{NE}}
.pos .lab{color:{PO}}
.neg{border-left:.3u dashed {NE};padding-left:.8u}
.pos{border-left:.3u solid {PO};padding-left:.8u}
.code{font-family:Consolas,monospace;font-size:1.15u;background:{P};color:{OB};padding:.4u .8u;border-radius:.4u;display:inline-block;align-self:flex-start}
.num{display:flex;align-items:center;justify-content:center;width:2.6u;height:2.6u;border-radius:50%;background:{P};color:{OB};font-weight:800;font-size:1.5u}
.arrow{align-self:center;font-size:2.6u;color:{AC}}
.row{display:flex;gap:1.1u;min-height:0}
.row>.card{flex:1}
.sw{height:4.4u;border-radius:.5u;border:1px solid {BS}}
.cap{font-size:1.05u}
.cap i{font-style:normal;font-family:Consolas,monospace;color:{TM}}
.band{background:{P};color:{OB};border-radius:.6u;padding:.9u 1.6u;font-size:1.5u;font-weight:700;display:flex;align-items:center;gap:1u}
.band b{color:{OB}}
.ba{display:flex;gap:1.1u;align-items:stretch}
.ba>div.bx{flex:1;background:#FFFFFF;border-radius:.6u;padding:.7u 1.1u;font-size:1.3u}
.bef{border:2px dashed {NE}}
.aft{border:2px solid {PO}}
.bef .lab{color:{NE}}
.aft .lab{color:{PO}}
.sage{background:{SAGE};color:{P};border-radius:.6u;padding:1.2u 1.8u;display:flex;align-items:center;justify-content:space-between}
.sage .h2{font-size:3.6u}
.card.ck{flex-direction:row;align-items:center;gap:1.2u;text-align:left}
.ck b{display:block;font-size:1.6u;color:{P}}
.ck span.t{display:block;font-size:1.2u}
.flex1{flex:1}
@keyframes up{from{opacity:0;transform:translateY(1u)}to{opacity:1;transform:none}}
@keyframes grow{from{width:0}}
</style>"""


def _units(css):
    return re.sub(r"(?<![\w.#])(\d*\.?\d+)u(?![a-z\w])", lambda m: "calc(var(--u)*%s)" % m.group(1), css)


def css_html():
    out = _units(CSS.replace("\n", ""))
    out = out.replace("{SAGE}", SAGE)
    for k, name in CSS_COLORS.items():
        out = out.replace("{%s}" % k, C(name))
    return out


def css_measure():
    return dax(chunks(css_html()))


def wrap(html, cls="d"):
    return dax([E("[_Css]"), *chunks(_units("<div class='%s'>%s</div>" % (cls, html)))])


def card(title, *paras, cls="", style=""):
    return "<div class='card %s' style='%s'><h3>%s</h3>%s</div>" % (cls, style, title, "".join(paras))


def p(text, label=None, cls=""):
    lab = "<span class='lab'>%s</span>" % label if label else ""
    return "<p class='%s'>%s%s</p>" % (cls, lab, text)


def swatch(name, label):
    return ("<div class='flex1'><div class='sw' style='background:%s'></div>"
            "<div class='cap'>%s <i>%s</i></div></div>" % (C(name), label, C(name)))


# ------------------------------------------------------- medidas por pestaña
def measures():
    M = {}
    t = TIERS
    P_, AC_, HL_ = C("Seed Brand Primary"), C("Seed Brand Accent"), C("Seed Brand Highlight")

    # 1 Portada
    mock_bad = ("<div style='background:#FFFFFF;border:3px solid #C0392B;border-radius:6px;padding:1u;font-family:Comic Sans MS,cursive;flex:1'>"
                "<div style='font-size:1.4u;color:#27AE60;font-weight:700'>Ventas 2026 (copia 3)</div>"
                "<div style='height:1.1u;width:80%;background:#E67E22;margin:.6u 0;border-radius:3px'></div>"
                "<div style='height:1.1u;width:55%;background:#8E44AD;margin:.6u 0;border-radius:3px'></div>"
                "<div style='height:1.1u;width:35%;background:#2980B9;margin:.6u 0;border-radius:3px'></div>"
                "<div style='font-size:1u;color:#BDC3C7'>texto gris clarito</div></div>")
    mock_good = ("<div style='background:#FFFFFF;border-top:.4u solid %s;border-radius:6px;padding:1u;flex:1'>"
                 "<div style='font-size:1.4u;color:%s;font-weight:800'>Ventas 2026</div>"
                 "<div style='height:1.1u;width:80%%;background:%s;margin:.6u 0;border-radius:3px'></div>"
                 "<div style='height:1.1u;width:55%%;background:%s;margin:.6u 0;border-radius:3px'></div>"
                 "<div style='height:1.1u;width:35%%;background:%s;margin:.6u 0;border-radius:3px'></div>"
                 "<div style='font-size:1u;color:%s'>texto con contraste AA</div></div>"
                 % (AC_, P_, P_, AC_, HL_, C("Text Body")))
    M["HTML Portada"] = wrap(
        "<div style='display:flex;gap:3u;flex:1;align-items:center'>"
        "<div style='flex:1.9;display:flex;flex-direction:column;gap:1.5u'>"
        "<div class='k'>The DataViz Factor Expert Summit · Noviembre 2026</div>"
        "<div class='h1'>%s</div>"
        "<div class='lead' style='font-size:2.2u'>Mismos datos. Dos reportes. <b>Uno se mantiene solo.</b></div>"
        "<div class='who'>%s</div>"
        "<div class='bars'><div class='bar' style='width:60%%;background:%s'></div>"
        "<div class='bar' style='width:42%%;background:%s'></div>"
        "<div class='bar' style='width:26%%;background:%s'></div></div>"
        "<div class='tag'>#HAPPY VIZ</div></div>"
        "<div style='flex:1;display:flex;flex-direction:column;gap:1.4u'>"
        "<div class='card' style='background:transparent;border:none;padding:0;animation-delay:.2s'><span class='lab' style='color:%s'>Sin sistema</span>%s</div>"
        "<div class='card' style='background:transparent;border:none;padding:0;animation-delay:.5s'><span class='lab' style='color:%s'>Con sistema</span>%s</div>"
        "</div></div>" % (TITULO_CHARLA, PONENTE, P_, AC_, HL_, P_, mock_bad, P_, mock_good), cls="d cover")

    # 2 Quién soy
    quien = ("<ul style='margin:0;padding-left:1.4u;font-size:1.5u;line-height:1.7'>"
             "<li>Escribo mucho en el grupo</li><li>Mando stickers</li><li>Duermo poco</li>"
             "<li>Tranquilizo a Mar y Mónica</li></ul>"
             "<div class='code' style='margin-top:.8u'>linkedin.com/in/ernesto-jimenez-borrego</div>")
    objetivos = ("<ul style='margin:0;padding-left:1.4u;font-size:1.5u;line-height:1.7'>"
                 "<li>Que entiendan qué es un design system</li>"
                 "<li>Que se animen a implementarlo en sus reportes</li>"
                 "<li>Que vean la demo y aplaudan al finalizar</li></ul>")
    agenda = ("<ol style='margin:0;padding-left:1.6u;font-size:1.5u;line-height:1.7'>"
              "<li>Qué es</li><li>Por qué importa</li><li>El limpiador</li><li>Cómo lo creé</li>"
              "<li>Qué tuve en cuenta</li><li>Demo en vivo</li><li>Aplausos y salida en hombros</li></ol>")
    M["HTML Quien"] = wrap(
        "<div class='h2'>Antes de empezar</div>"
        "<div class='grid g3'>" +
        card("%s" % PONENTE, quien) + card("Objetivos", objetivos) + card("Agenda", agenda) + "</div>")

    # 3 Qué es
    cards = "".join(card(n, p(sub, cls="q"), p(tx), p(sin, "Sin esto", "neg"), "<div class='code'>%s</div>" % ej)
                    for n, sub, tx, sin, ej in CAPAS)
    M["HTML Capas"] = wrap(
        "<div class='h2'>¿Qué es un design system?</div>"
        "<div class='lead'>Es el conjunto de <b>decisiones de aspecto que se toman una sola vez</b> (colores, tipografías, "
        "tamaños, espacios y la forma de cada componente) y que cada reporte <b>hereda</b> en lugar de repetir. "
        "Como la guía de estilo de una empresa: no dice cómo es cada folleto, dice cómo se ve cualquiera.</div>"
        "<div class='grid g4'>%s</div>"
        "<div class='band'>Cuatro capas. Una sola idea: decidir una vez, heredar siempre.</div>" % cards)

    # 4 Por qué importa
    cards = "".join(card(n, p(q, cls="q"), p(sin, "Sin sistema", "neg"), p(con, "Con sistema", "pos"))
                    for n, q, sin, con in BENEFICIOS)
    M["HTML Beneficios"] = wrap(
        "<div class='h2'>¿Por qué importa?</div>"
        "<div class='lead'>Sin sistema, <b>cada cambio se paga muchas veces</b>: una por visual, una por página, una por reporte.</div>"
        "<div class='grid g2'>%s</div>"
        "<div class='band'>Con sistema decides una vez y heredas siempre. Eso es lo que compras.</div>" % cards)

    # 5 El limpiador
    steps = "".join(
        "<div class='card'><div class='num'>%d</div><h3>%s</h3>%s%s</div>" % (i, n, p(q, cls="q"), p(tx))
        for i, (n, q, tx) in enumerate(LIMPIADOR, 1))
    M["HTML Limpiador"] = wrap(
        "<div class='h2'>El limpiador: cómo rescato un reporte desordenado</div>"
        "<div class='lead'>Es un <b>fichero de Python</b> (<span style='font-family:Consolas,monospace'>clean.py</span>) que escribí con apoyo de Claude. "
        "Quita el formato escrito a mano que el tema ya puede dar. <b>No toca datos ni medidas.</b> "
        "Es mi método, no un estándar.</div>"
        "<div class='grid g5'>%s</div>"
        "<div class='ba'><div class='bx bef'><span class='lab'>Antes · escrito a mano en el visual</span>"
        "fontFamily: Verdana · color: #2A5298 · tamaño: 14</div>"
        "<div class='arrow'>→</div>"
        "<div class='bx aft'><span class='lab'>Después · el visual hereda</span>(sin propiedades: manda el tema)</div></div>" % steps)

    # 6 Cómo se creó
    M["HTML Flujo"] = wrap(
        "<div class='h2'>¿Cómo se creó el mío?</div>"
        "<div class='row' style='flex:1.7'>"
        "<div class='card' style='flex:1.1'><h3>1 · El archivo de la marca</h3>"
        "<p>Un archivo de texto (YAML) con tres colores, una tipografía y el fondo. "
        "Es la única decisión de color que tomo a mano.</p><div class='code'>clients/acme.yaml</div>"
        "<h3 style='margin-top:.6u'>2 · El build</h3>"
        "<p>Deriva los tonos, valida el contraste y genera cuatro salidas:</p>"
        "<div class='code'>python build.py</div></div>"
        "<div class='grid g2' style='flex:2.4'>" +
        card("Tema", p("Main_Theme.json: lo aplico en Power BI Desktop. Pinta fuentes, textos, ejes, tablas y segmentaciones."), cls="s1") +
        card("Excel de tokens", p("Tokens.xlsx con %d tokens. Lo subo al Lakehouse y el modelo lo lee en una tabla." % t["_total"])) +
        card("Medidas de color", p("%d medidas DAX (_Color …) que leen el Excel. Las uso en el formato condicional (fx)." % t["_medidas"])) +
        card("Documentación", p("design-system.html: la guía del sistema para quien lo use, generada con los mismos tokens.")) +
        "</div></div>"
        "<div class='grid g2' style='flex:.8'>"
        "<div class='card' style='border-top-color:%s'><h3>Lo controla el tema</h3>"
        "<p style='font-size:1.5u'>Fuentes, colores de textos, ejes, tablas, segmentaciones, fondos y bordes. <b>Cambia al aplicar el tema.</b></p></div>"
        "<div class='card' style='border-top-color:%s'><h3>Lo controla fx</h3>"
        "<p style='font-size:1.5u'>Colores de barras, KPI y semáforos enlazados a las medidas. <b>Cambia al subir el Excel y refrescar el modelo.</b></p></div></div>"
        "<div class='band'>Me apoyé en Claude para escribir el limpiador y rellenar los tokens. Las decisiones de diseño, esas son mías.</div>"
        % (AC_, HL_))

    # 7 Decisiones
    cards = ""
    for i, (n, q, tx, por, cost) in enumerate(DECISIONES):
        cards += card(n, p(q, cls="q"), p(tx), p(por, "Por qué lo decidí"), p(cost, "Lo que me costó", "neg"),
                      cls="s2" if i < 3 else "s3")
    M["HTML Decisiones"] = wrap(
        "<div class='h2'>¿Qué tuve en cuenta?</div><div class='grid g6'>%s</div>" % cards)

    # 8 Demo
    steps = "".join(
        "<div class='card'><div class='num'>%d</div><h3>%s</h3>%s%s<div class='code'>%s</div>%s</div>"
        % (i, n, p(q, cls="q"), p(tx), cmd, p(res, "Qué se ve"))
        for i, (n, q, tx, cmd, res) in enumerate(PASOS, 1))
    M["HTML Pasos"] = wrap(
        "<div class='h2'>Demo en vivo</div>"
        "<div class='grid g5' style='flex:3'>%s</div>"
        "<div class='row' style='flex:.7'>%s</div>" % (
            steps,
            swatch("Seed Brand Primary", "Primario") + swatch("Seed Brand Accent", "Acento") +
            swatch("Seed Brand Highlight", "Resaltado") + swatch("Sentiment Positive Base", "Positivo") +
            swatch("Sentiment Negative Base", "Negativo") + swatch("Sentiment Warning Base", "Aviso")))

    # 9 Cierre
    ck = "".join("<div class='card ck'><div class='num'>%d</div><div><b>%s</b><span class='t'>%s</span></div></div>" % (i, a, b)
                 for i, (a, b) in enumerate(CIERRE, 1))
    M["HTML Cierre"] = wrap(
        "<div class='h2'>¿Qué me llevo?</div>"
        "<div class='row' style='flex:1'>"
        "<div class='grid' style='flex:1.5;grid-template-columns:1fr'>%s</div>"
        "<div style='flex:1;display:flex;flex-direction:column;gap:1.1u'>"
        "<div class='card neg' style='flex:1;border-top-color:%s'><h3 style='color:%s'>Sin sistema</h3>"
        "<p style='font-size:1.5u'>Cada reporte inventa su aspecto.</p><p style='font-size:1.5u'>Cambiar la marca es repintar a mano.</p>"
        "<p style='font-size:1.5u'>Nadie sabe cuál es el azul correcto.</p></div>"
        "<div class='card pos' style='flex:1;border-top-color:%s'><h3 style='color:%s'>Con sistema</h3>"
        "<p style='font-size:1.5u'>El reporte hereda el aspecto.</p><p style='font-size:1.5u'>Cambiar la marca es cambiar un archivo.</p>"
        "<p style='font-size:1.5u'>Lo que se publica ya cumple.</p></div></div></div>"
        "<div class='sage'><div class='h2'>¿Preguntas?</div><div class='who'>Decide una vez. Hereda siempre.</div></div>"
        % (ck, C("Sentiment Negative Base"), C("Sentiment Negative Base"),
           C("Sentiment Positive Base"), C("Sentiment Positive Base")))
    return M


# ---------------------------------------------------------------- TMDL
def build_tables(h):
    """h = modulo build_model (col, m_table, table_file, partition, q)."""
    out = {}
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
