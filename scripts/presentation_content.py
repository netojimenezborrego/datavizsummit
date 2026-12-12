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
TITULO_CHARLA = "¿Qué es un design system y por qué implementarlo en Power BI?"
PONENTE = "Ernesto Jiménez (Neto)"

# --------------------------------------------------------------- contenido
# Voz: primera persona, directa, con guasa. Todo en una sola pasada, como lo diría en la sala.
FECHA = "13 de diciembre de 2026"

DESARROLLADORES = [
    ("Los colores", "Uno ama el azul. Otra, el verde esperanza. Y alguien, el naranja que «llama la atención»."),
    ("La tipografía", "La de siempre, la «más moderna», o la que venía por defecto y nadie tocó."),
    ("Los tamaños", "Títulos de 12, de 14, de 20… según el día y el humor."),
    ("El resto", "Bordes, fondos, espacios y alineaciones, visual por visual."),
]

BENEFICIOS = [
    ("Imagen corporativa", "«¿Esto es de la misma empresa?»",
     "Todos los reportes llevan los colores y la tipografía de la marca, sin importar quién los haya hecho. "
     "La empresa se reconoce a primera vista."),
    ("Accesible y con marca", "Que se lea y que se vea nuestro",
     "Los colores salen de la marca pero pasan por un contraste mínimo. Se leen bien, también con deficiencias "
     "visuales, y nadie tiene que acordarse de comprobarlo."),
    ("Cero tiempo en estética", "Yo vine a hacer análisis, no a pintar",
     "Quien desarrolla ya no pierde tiempo eligiendo colores ni configurando cada visual: el reporte nace "
     "bien y se dedica a los datos."),
    ("Cambios «rápidos» de verdad", "«Es solo cambiar el azul…»",
     "Cuando piden otro color u otra fuente, cambio un archivo, genero y todo lo hereda. "
     "Antes eran horas repitiendo lo mismo en cada informe."),
    ("Coherencia entre autores", "Mismo estilo, distinta mano",
     "Lo mismo se ve igual en todas las páginas, informes y autores. Dos personas distintas, un solo criterio."),
    ("Mantenimiento y velocidad", "Un reporte nuevo en minutos",
     "Un reporte nuevo ya arranca con el aspecto correcto, y mantenerlo es tocar un sitio, no cien."),
]

LIMPIADOR = [
    ("Lee el tema", "Qué hereda el reporte",
     "Abre el tema de la marca y apunta qué define: fuentes, tamaños, colores de ejes y fondos. "
     "Solo puedo quitar lo que el tema ya sabe dar."),
    ("Recorre los visuales", "Página por página",
     "Anota qué formato tiene escrito a mano cada visual: color, fuente, tamaño, bordes. "
     "Solo lee: todavía no cambia nada."),
    ("Quita lo que sobra", "Si el tema lo da, el visual hereda",
     "Si una propiedad pide algo que el tema ya resuelve, la borra. "
     "Mañana cambia el tema y el visual cambia con él."),
    ("Respeta lo que no toca", "Hay cosas que se quedan",
     "Lo enlazado con fx, los cuadros de texto y los colores de serie se quedan. "
     "Las excepciones las pido yo, de forma explícita."),
    ("Informa antes de tocar", "Primero un ensayo",
     "Por defecto no escribe nada: cuenta qué quitaría. Si me gusta, guarda una copia limpia al lado, "
     "sin tocar el original. Y lista lo que sigue escrito a mano."),
]

DECISIONES = [
    ("Accesibilidad visual", "Que se lea, también con deficiencias visuales",
     "Contraste AA (4,5:1) validado antes de entregar; títulos hacia AAA. El color nunca va solo: "
     "lo acompaña un signo o un texto. Rojo apagado y verde azulado se distinguen con daltonismo, "
     "y cada visual lleva texto alternativo.",
     "Porque la marca no puede depender de que alguien se acuerde.",
     "A veces el tono del manual no pasa y se oscurece."),
    ("Color y tipografía, juntos", "No se eligen por separado",
     "Una fuente fina con un color pálido no se lee, aunque cada uno sea precioso por separado. Escucho a los "
     "usuarios y lo combino con lo que sé de diseño.",
     "Porque ni el gusto de uno solo ni el manual a rajatabla funcionan.",
     "Hay que conversar con la gente antes de fijar nada."),
    ("Color con significado", "Un color, un mensaje",
     "Verde azulado es positivo, rojo apagado es negativo y ámbar es aviso, siempre con el mismo tono en "
     "todo el reporte.",
     "Quien ve dos rojos distintos deja de fiarse de los dos.",
     "Renuncio al rojo «bonito» como decoración."),
    ("Presets propios", "Un nombre en vez de diez propiedades",
     "Un preset es un formato guardado con nombre (tamaño, bordes, fuente) que aplicas a un visual con un clic. "
     "DVF es el nombre de mi sistema; Fluent, el de Microsoft, cuyos presets ya vienen con Power BI.",
     "Porque un tema fija colores y fuentes, pero no la forma de un componente.",
     "Mantenerlos a la par del tema y no pisar los de Fluent."),
    ("Los límites", "Lo que ningún tema alcanza",
     "Los degradados de la matriz usan hexadecimales fijos y el texto de los cuadros de texto no lo toca "
     "ni el tema ni el limpiador.",
     "Prefiero decir dónde acaba el sistema que prometer una cobertura total.",
     "Esos dos puntos se revisan a mano cuando cambia la marca."),
]

PASOS = [
    ("Enseño el desorden", "El reporte malo",
     "Primero lo malo: mismos datos, pero cada visual con su fuente, su azul y su borde.",
     "AcmeSegurosMalo", "Un reporte que cada autor pintó a su manera."),
    ("Enseño el orden", "El reporte con sistema",
     "Los mismos datos, con el tema y las medidas de color del sistema.",
     "AcmeSeguros", "Misma información, un solo criterio."),
    ("Cambio el color", "Una línea del archivo",
     "Edito el color primario. Es la única decisión que tomo: el resto se calcula.",
     "clients/acme.yaml", "Todavía no cambia nada."),
    ("Genero todo", "Un comando, cuatro salidas",
     "Deriva los tonos, valida el contraste y escribe tema, Excel, medidas y documentación.",
     "python build.py --client acme", "Aparece la carpeta out/acme."),
    ("Subo el Excel", "Cambia lo enlazado por fx",
     "Reemplazo Tokens.xlsx en el Lakehouse y refresco el modelo.",
     "Lakehouse → Files", "Cambian las barras y los KPI."),
    ("Aplico el tema", "Cambia todo lo demás",
     "Instalo el tema en el reporte, hago commit y Actualizar todo.",
     "build.py --client acme --apply", "Cambian textos, ejes y tablas."),
    ("Limpio el reporte malo", "Del desorden al sistema",
     "Un ensayo: me cuenta qué quitaría. Luego una copia limpia en otra carpeta, le aplico el tema y abro las dos para comparar.",
     "clean.py --out · build.py --apply", "Adopta la marca; lo escrito a mano en cuadros de texto sigue ahí."),
]

CIERRE = [
    ("Elige colores y tipografía juntos", "Escucha a tus usuarios y combínalo con lo que sabes de diseño."),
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
.h1{font-size:3.7u;line-height:1.05;font-weight:800;color:{P};margin:0}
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
.g3 .card p{font-size:1.55u}.g3 .card .q{font-size:1.4u}.tk p{font-size:1.6u}.tk .xl{font-size:1.3u}.dense .card p{font-size:1.25u}.dense .card h3{font-size:1.8u}.dense .num{width:2.2u;height:2.2u;font-size:1.3u}.g6 .card p{font-size:1.2u}.g6 .card h3{font-size:1.75u}.g5 .card p{font-size:1.6u}.g5 .card h3{font-size:2.1u}.g5 .card .q{font-size:1.4u}.g5 .code{font-size:1.05u}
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
.evt{flex:none;text-align:right;font-size:1.05u;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:{TM}}
.ag{display:flex;flex-wrap:wrap;gap:.5u;align-items:center}
.ag span.l{font-size:1.2u;font-weight:800;letter-spacing:.14em;text-transform:uppercase;margin-right:.3u}
.ag span.c{background:rgba(255,255,255,.55);border-radius:2u;padding:.25u .8u;font-size:1.1u;font-weight:600}
.ag span.c b{font-weight:800}
.sticky{background:#FFFDF2;color:{TB};padding:.8u 1.2u;border-radius:.3u;box-shadow:.2u .3u .9u rgba(0,0,0,.28);font-family:'Segoe Print','Comic Sans MS',cursive;font-size:1.4u;line-height:1.25;transition:transform .2s ease;animation:fade .6s ease both}
.sticky:hover{transform:rotate(0deg) scale(1.08)!important;z-index:9}
.sticky b{font-family:'Segoe UI',Arial,sans-serif;font-size:1.05u;letter-spacing:.1em;text-transform:uppercase;color:{P};display:block;margin-bottom:.2u}
.bub{border-radius:1.2u;padding:.9u 1.5u;font-size:1.65u;max-width:72%;animation:up .6s ease both;transition:transform .2s ease}
.bub:hover{transform:scale(1.03)}
.bub.u{background:{SS};align-self:flex-start;border-bottom-left-radius:.2u}
.bub.me{background:{P};color:{OB};align-self:flex-end;border-bottom-right-radius:.2u}
.bub small{display:block;font-size:.95u;text-transform:uppercase;letter-spacing:.1em;font-weight:800;opacity:.8}
.xl{border-collapse:collapse;font-family:Consolas,monospace;font-size:1.1u;background:#FFFFFF}
.xl td,.xl th{border:1px solid {BS};padding:.25u .7u;text-align:left}
.xl th{background:{SS};color:{P}}
.mini{background:#FFFFFF;border-radius:.5u;padding:.8u;flex:1;box-shadow:0 .2u .6u rgba(0,0,0,.18)}
@keyframes fade{from{opacity:0}to{opacity:1}}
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


EVT = "<div class='evt'>The DataViz Factor Expert Summit · #HAPPYVIZ</div>"


def wrap(html, cls="d", evt=True):
    return dax([E("[_Css]"), *chunks(_units("<div class='%s'>%s%s</div>" % (cls, html, EVT if evt else "")))])


def card(title, *paras, cls="", style=""):
    return "<div class='card %s' style='%s'><h3>%s</h3>%s</div>" % (cls, style, title, "".join(paras))


def p(text, label=None, cls=""):
    lab = "<span class='lab'>%s</span>" % label if label else ""
    return "<p class='%s'>%s%s</p>" % (cls, lab, text)


def swatch(name, label):
    return ("<div class='flex1'><div class='sw' style='background:%s'></div>"
            "<div class='cap'>%s <i>%s</i></div></div>" % (C(name), label, C(name)))


# ------------------------------------------------------- medidas por pestaña
def mini(titulo, font, tcolor, barcolors, border, txt, txtcolor):
    bars = "".join("<div style='height:1u;width:%d%%;background:%s;margin:.5u 0;border-radius:3px'></div>" % (w, c)
                   for w, c in zip((85, 60, 38), barcolors))
    return ("<div class='mini' style='font-family:%s;%s'><div style='font-size:1.3u;color:%s;font-weight:700'>%s</div>%s"
            "<div style='font-size:.95u;color:%s'>%s</div></div>" % (font, border, tcolor, titulo, bars, txtcolor, txt))


def measures():
    M = {}
    t = TIERS
    P_, AC_, HL_ = C("Seed Brand Primary"), C("Seed Brand Accent"), C("Seed Brand Highlight")
    NE_, PO_, TB_ = C("Sentiment Negative Base"), C("Sentiment Positive Base"), C("Text Body")

    # 1 Portada (incluye quién soy)
    def sticky(titulo, texto, rot, delay):
        return ("<div class='sticky' style='transform:rotate(%sdeg);animation-delay:%ss'><b>%s</b>%s</div>"
                % (rot, delay, titulo, texto))
    sobre_mi = ("<div style='display:grid;grid-template-columns:1fr 1fr;gap:1.1u'>"
                + sticky("Power BI User Group Barcelona (PUG)", "Soy parte de la organización. Mi rol: sacar adelante los eventos online.", -1, 0).replace("style='", "style='grid-column:span 2;", 1)
                + sticky("Escribo mucho en el grupo", "Y mando stickers", -2.5, .1)
                + sticky("Duermo poco", "Por eso automatizo", 2, .25)
                + sticky("Tranquilizo a Mar y Mónica", "Es parte del trabajo", 1.5, .4)
                + sticky("Encuéntrame en LinkedIn", "Ernesto Jiménez Borrego", -1.5, .55)
                + "</div>")
    objetivos = ("<div style='display:grid;grid-template-columns:repeat(3,1fr);gap:1.1u'>"
                 + sticky("Objetivo 1", "Que entiendan qué es un design system", -1.5, .7)
                 + sticky("Objetivo 2", "Que se animen a implementarlo", 2, .85)
                 + sticky("Objetivo 3", "Que vean la demo y aplaudan al final", -2, 1)
                 + "</div>")
    notas = ("<div class='ag' style='margin:0 0 -.6u'><span class='l'>Sobre mí</span></div>" + sobre_mi +
             "<div class='ag' style='margin:.4u 0 -.6u'><span class='l'>Objetivos</span></div>" + objetivos)
    agenda = ["¿Qué es?", "¿Por qué importa?", "El limpiador", "¿Cómo lo creé?", "¿Qué tuve en cuenta?", "Demo en vivo",
              "Aplausos y salida en hombros"]
    chips = "".join("<span class='c'><b>%d</b> · %s</span>" % (i, a_) for i, a_ in enumerate(agenda, 1))
    M["HTML Portada"] = wrap(
        "<div style='display:flex;justify-content:space-between;align-items:baseline'>"
        "<div class='k'>The DataViz Factor Expert Summit · %s</div><div class='tag'>#HAPPYVIZ</div></div>"
        "<div style='display:flex;gap:3u;flex:1;align-items:center'>"
        "<div style='flex:1.5;display:flex;flex-direction:column;gap:1.6u'>"
        "<div class='h1'>%s</div>"
        "<div class='lead' style='font-size:2.1u'>Porque alguien siempre pide un cambio «rápido»…</div></div>"
        "<div style='flex:1.25;display:flex;flex-direction:column;gap:1.2u'>"
        "<div class='who' style='font-size:2.6u'>%s</div>%s</div></div>"
        "<div class='ag'><span class='l'>Agenda</span>%s</div>"
        % (FECHA, TITULO_CHARLA, PONENTE, notas, chips), cls="d cover", evt=False)

    # 2 Qué es
    tokens = ("<div class='card tk' style='grid-row:span 3'><h3>Tokens</h3><p class='q'>Las decisiones, con nombre</p>"
              "<p>Un token es un valor con nombre. En vez de escribir <b>#1F3A5F</b> en cada visual, el reporte dice "
              "«el color primario de la marca». Tres colores y una tipografía bastan: de ahí salen, calculados, todos los demás tonos.</p>"
              "<table class='xl'><tr><th>token_id</th><th>value</th></tr>"
              "<tr><td>seed.brand.primary</td><td>%s</td></tr>"
              "<tr><td>accent.500</td><td>%s</td></tr>"
              "<tr><td>sentiment.negative</td><td>%s</td></tr></table>"
              "<p><span class='lab'>¿Y por qué en un Excel?</span>Porque cualquiera sabe editarlo y Power BI lo lee como una tabla. "
              "Cambio una celda, refresco, y todo lo que lee de ahí cambia.</p></div>" % (P_, C("Accent 500"), NE_))
    otros = (card("Tema", p("Un archivo JSON que Power BI aplica a todo el reporte: textos, ejes, tablas, segmentaciones. Un visual nuevo ya nace con la marca."))
             + card("Presets", p("Un formato guardado con nombre (tamaño, bordes, espacios) que se aplica a un visual con un clic."))
             + card("Reglas", p("El contraste mínimo, qué color significa qué y qué se revisa antes de publicar. Se validan, no se recuerdan.")))
    M["HTML Capas"] = wrap(
        "<div class='h2'>¿Qué es un design system?</div>"
        "<div class='lead'>Es el conjunto de <b>decisiones de aspecto que se toman una sola vez</b> (colores, tipografías, "
        "tamaños, espacios) y que cada reporte <b>hereda</b> en lugar de repetir. "
        "Como la guía de estilo de una empresa. Cuatro capas:</div>"
        "<div class='grid' style='grid-template-columns:1.2fr 1fr;grid-template-rows:repeat(3,1fr)'>%s%s</div>"
        "<div class='band'>Decidir una vez, heredar siempre. Lo demás son detalles (que luego veremos).</div>"
        % (tokens, otros))

    # 3 Por qué importa
    minis = (mini("Reporte de Ana", "Georgia,serif", "#2E7D32", ("#2E7D32", "#81C784", "#A5D6A7"), "border-left:.4u solid #2E7D32", "Ventas, 12 pt", "#777777")
             + mini("Reporte de Luis", "Arial Black,Arial", "#C0392B", ("#C0392B", "#E67E22", "#F1C40F"), "border:2px solid #C0392B", "Ventas, 18 pt", "#999999")
             + mini("Reporte de Marta", "Courier New,monospace", "#6C3483", ("#6C3483", "#2980B9", "#16A085"), "border-top:.4u dashed #6C3483", "Ventas, 14 pt", "#BBBBBB"))
    dev = "".join(card(t_, p(x)) for t_, x in DESARROLLADORES)
    M["HTML Problema"] = wrap(
        "<div class='h2'>¿Por qué importa?</div>"
        "<div style='display:flex;flex-direction:column;gap:.8u'>"
        "<div class='bub u'><small>Usuario, un viernes a las 17:55</small>«Oye, ¿puedes cambiar el azul por otro? Es un cambio rápido.»</div>"
        "<div class='bub me'><small>Yo, por dentro</small>«Rápido… en todos los informes, páginas y visuales. Adiós, fin de semana.»</div></div>"
        "<div class='lead'>Pasa porque <b>cada desarrollador tiene su propia visión</b> de cómo debe verse un reporte, y suele decidir solo, "
        "visual por visual:</div>"
        "<div class='grid g4' style='flex:.9'>%s</div>"
        "<div style='display:flex;gap:1.1u;flex:1.1;min-height:0'>%s</div>"
        "<div class='band'>Tres reportes, tres estilos, y el mismo cambio «rápido» repetido en cada uno.</div>" % (dev, minis))

    # 4 Qué ganas
    cards = "".join(card(n, p(q, cls="q"), p(tx)) for n, q, tx in BENEFICIOS)
    M["HTML Beneficios"] = wrap(
        "<div class='h2'>¿Y qué gano con esto?</div>"
        "<div class='lead'>La idea de fondo: <b>una imagen corporativa</b>, con colores accesibles y acordes a la marca, "
        "y desarrolladores que <b>no pierden el tiempo pensando en estética</b> ni configurando cada visual.</div>"
        "<div class='grid g3' style='grid-template-rows:1fr 1fr'>%s</div>"
        "<div class='band'>Decido una vez. Hereda siempre. Y el viernes a las 17:55, me voy a casa.</div>" % cards)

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
        card("Tema", p("Main_Theme.json. Se aplica en Power BI Desktop o en el servicio. Pinta fuentes, textos, ejes, tablas y segmentaciones.")) +
        card("Excel de tokens", p("Tokens.xlsx con %d tokens. Puede vivir donde quieras (Lakehouse, SharePoint, OneDrive…) mientras Power BI pueda llegar a él." % t["_total"])) +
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
    cards = "".join(card(n, p(q, cls="q"), p(tx), p(por, "Por qué lo decidí"), p(cost, "Lo que me costó", "neg"),
                         cls="s2" if i < 3 else "s3")
                    for i, (n, q, tx, por, cost) in enumerate(DECISIONES))
    M["HTML Decisiones"] = wrap(
        "<div class='h2'>¿Qué tuve en cuenta?</div><div class='grid g6' style='grid-template-rows:1.38fr 1fr'>%s</div>" % cards)

    # 8 Demo
    pal = ("<div class='card' style='justify-content:center;text-align:center'><h3>Y si algo falla…</h3>"
           "<p>Respiro hondo. Es una demo en vivo: fallar es parte de la tradición.</p></div>")
    steps = "".join(
        "<div class='card'><div class='num'>%d</div><h3>%s</h3>%s%s<div class='code'>%s</div>%s</div>"
        % (i, n, p(q, cls="q"), p(tx), cmd, p(res, "Qué se ve"))
        for i, (n, q, tx, cmd, res) in enumerate(PASOS, 1))
    M["HTML Pasos"] = wrap(
        "<div class='h2'>Demo en vivo</div><div class='grid g4 dense' style='grid-template-rows:1fr 1fr'>%s%s</div>" % (steps, pal))

    # 9 Cierre
    ck = "".join("<div class='card ck'><div class='num'>%d</div><div><b>%s</b><span class='t'>%s</span></div></div>" % (i, a, b)
                 for i, (a, b) in enumerate(CIERRE, 1))
    M["HTML Cierre"] = wrap(
        "<div class='h2'>¿Qué me llevo?</div>"
        "<div class='row' style='flex:1'>"
        "<div class='grid' style='flex:1.5;grid-template-columns:1fr'>%s</div>"
        "<div style='flex:1;display:flex;flex-direction:column;gap:1.1u'>"
        "<div class='card neg' style='flex:1;border-top-color:%s'><h3 style='color:%s'>Sin sistema</h3>"
        "<p style='font-size:1.5u'>Cada reporte inventa su aspecto.</p><p style='font-size:1.5u'>El cambio «rápido» es repintar a mano.</p>"
        "<p style='font-size:1.5u'>Nadie sabe cuál es el azul correcto.</p></div>"
        "<div class='card pos' style='flex:1;border-top-color:%s'><h3 style='color:%s'>Con sistema</h3>"
        "<p style='font-size:1.5u'>El reporte hereda el aspecto.</p><p style='font-size:1.5u'>El cambio «rápido» es cambiar un archivo.</p>"
        "<p style='font-size:1.5u'>Lo que se publica ya cumple.</p></div></div></div>"
        "<div class='sage'><div class='h2'>¿Preguntas?</div><div class='who'>Y si no hay, aplausos.</div></div>"
        % (ck, NE_, NE_, PO_, PO_))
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
