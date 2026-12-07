"""Contenido y medidas HTML de la presentacion (reporte "Acme Seguros - Presentacion").

Lo usa scripts/build_model.py para añadir al modelo AcmeSeguros:
  - cuatro tablas incrustadas que alimentan las segmentaciones: Capas, Limpiador,
    Decisiones y Pasos
  - la tabla de medidas `Presentacion` con una medida HTML por bloque

Los colores salen de los tokens del Design System (design-system/out/acme) y se fijan
al generar el modelo: la presentacion no depende de Tokens ni del Lakehouse.
"""

# --------------------------------------------------------------- contenido
# Cada tabla alimenta una segmentacion en mosaico (Titulo) y un bloque HTML que muestra
# la fila elegida. Voz: primera persona, directa.
CAPAS = [
    (1, "Tokens", "Las decisiones con nombre",
     "Son las decisiones básicas, escritas una sola vez y con nombre: tres colores de marca, una "
     "tipografía y una escala de tamaños. De ahí salen, calculados, todos los tonos que el reporte necesita. "
     "Nadie vuelve a escribir un hexadecimal a mano.",
     "Cada persona elige «su» azul. Al final hay varios azules casi iguales en el mismo reporte y nadie sabe cuál es el correcto.",
     "seed.brand.primary → el azul de la marca"),
    (2, "Tema", "Lo que Power BI lee por defecto",
     "Es un archivo JSON que Power BI aplica a todo el reporte: textos, ejes, tablas, segmentaciones, "
     "tarjetas. Un visual nuevo ya nace con la marca puesta, sin que yo toque nada.",
     "Cada visual que arrastras trae los colores de fábrica de Power BI y hay que repintarlo uno por uno.",
     "Main_Theme.json"),
    (3, "Presets", "Combinaciones con nombre",
     "Un preset es una combinación de formato con nombre para un componente: una tarjeta KPI, una tabla "
     "cómoda o una densa. Se elige en el visual, no se dibuja. Los míos llevan el prefijo DVF.",
     "Dos tablas del mismo reporte con tamaños, bordes y espaciados distintos, porque cada una se dibujó a ojo.",
     "DVF KPI Primary · DVF Comfortable"),
    (4, "Reglas", "Lo que un archivo no puede fijar",
     "Son los acuerdos que no caben en un tema: el contraste mínimo del texto, qué color significa qué, "
     "cuánto espacio dejar entre visuales y qué se revisa antes de publicar. Se validan, no se recuerdan.",
     "Se publica un reporte con texto gris claro sobre blanco y el rojo se usa unas veces para «malo» y otras para decorar.",
     "Contraste AA · rojo solo para lo negativo"),
]

LIMPIADOR = [
    (1, "Lee el tema", "Primero entiende qué hereda el reporte",
     "Antes de tocar nada, abre el tema de la marca y apunta qué define ya: familias de fuente, tamaños de "
     "texto, colores de ejes, etiquetas, fondos y bordes de cada tipo de visual. Esa lista es el criterio: "
     "solo se puede borrar lo que el tema ya sabe dar.",
     "Si el tema no define algo, el limpiador no lo toca. No inventa ni reemplaza: compara.",
     "Tema de la marca", "Segoe UI · azul marino · tamaños del tema"),
    (2, "Recorre cada visual", "Página por página, visual por visual",
     "Abre cada página y cada visual del reporte y anota qué formato tiene escrito a mano: color de fuente, "
     "tamaño, familia, bordes, fondos, sombras. Así se ve exactamente dónde se ha ido el reporte por su cuenta.",
     "Es lectura: en este paso no se cambia nada. Los datos y las medidas ni se miran.",
     "Cada visual con su propio estilo", "Inventario de lo escrito a mano"),
    (3, "Quita lo que el tema ya da", "Si el tema lo cubre, el visual hereda",
     "Cuando una propiedad escrita a mano pide algo que el tema ya resuelve, la borra, y el visual pasa a heredar "
     "del tema. Si la propiedad pide algo distinto al tema, se cuenta como desviación para que la revises.",
     "Borrar no es «poner el valor del tema»: es quitar la propiedad. Si mañana cambia el tema, el visual cambia con él.",
     "fontFamily: Verdana · color: #2A5298", "(hereda del tema)"),
    (4, "Respeta lo que no se toca", "Hay cosas que se quedan a propósito",
     "Los colores enlazados por fx (medidas), los cuadros de texto y los colores de serie se quedan. Los de "
     "serie solo se tocan si lo pido. Y puedo excluir tipos de visual u objetos concretos cuando un reporte "
     "necesita una excepción.",
     "Cada exclusión se pide con una opción explícita: nada se salta en silencio.",
     "fx · cuadros de texto · series", "Intactos"),
    (5, "Te cuenta antes de tocar", "Primero un ensayo, después decides",
     "Por defecto solo informa: qué quitaría y qué dejaría. Si me gusta, guarda una copia limpia al lado o "
     "modifica el reporte en su sitio. Al final deja una lista de lo que sigue escrito a mano para que lo "
     "revise una persona.",
     "El reporte original no se modifica hasta que yo lo pido.",
     "Ensayo (por defecto)", "Copia limpia · escritura en sitio"),
]

DECISIONES = [
    (1, "Contraste AA", "Si no se lee, no sirve",
     "El generador mide el contraste entre cada texto y su fondo antes de entregar nada. Si algún par no llega "
     "a AA (4,5:1), no hay tema. Los títulos van más lejos: apuntan a AAA.",
     "Porque la marca no puede depender de que alguien se acuerde de revisarlo. Una regla que se valida se cumple; una que se recuerda, no.",
     "A veces el tono de la marca no pasa: el sistema lo oscurece solo y hay que aceptar que no es exactamente el del manual."),
    (2, "Color con significado", "Cada color dice algo, siempre lo mismo",
     "Verde azulado es positivo, rojo apagado es negativo y ámbar es aviso, en todo el reporte y siempre con "
     "el mismo tono. El color nunca va solo: lo acompaña un signo o un texto.",
     "Porque quien ve un rojo en una página y un rojo distinto en otra deja de fiarse de los dos. Y porque una de cada doce personas no distingue bien esos tonos.",
     "Hay que renunciar al rojo «bonito» como decoración. Si la marca ya tiene un verde, elijo el par rojo-azulado."),
    (3, "Dos rutas", "Lo enlazado cambia con el modelo; el resto, con el tema",
     "Hay dos formas de dar color. Las medidas leen el Excel de tokens y cambian al refrescar el modelo. "
     "Todo lo demás viene del tema y cambia al aplicarlo. Las dos salen de la misma fuente.",
     "Porque Power BI no deja que un tema controle todo, y el formato condicional solo se enlaza con medidas. Había que aceptar las dos rutas y explicarlas.",
     "Un cambio de color exige dos pasos. Si olvido uno, el reporte queda a medias; por eso la demo los hace en orden."),
    (4, "Presets propios", "Un nombre en vez de diez propiedades",
     "Tarjetas, tablas, matrices y botones salen de presets con el prefijo DVF, para no chocar con los de "
     "Fluent. Se eligen en el panel de formato y no hay nada que dibujar.",
     "Porque un tema fija colores y fuentes, pero no la forma de un componente. Un preset sí.",
     "Hay que mantenerlos a la par del tema y avisar al equipo de cuáles existen."),
    (5, "Los límites", "Lo que ningún tema alcanza",
     "Los degradados de la matriz usan hexadecimales fijos y el texto de los cuadros de texto no lo tocan "
     "ni el tema ni el limpiador. Lo dejo escrito en la documentación del sistema.",
     "Porque prefiero decir dónde acaba el sistema que prometer una cobertura total que no tengo.",
     "Esos dos puntos se revisan a mano cuando cambia la marca."),
]

PASOS = [
    (1, "Cambio el color", "Una línea del archivo de la marca",
     "Abro el archivo de la marca y cambio un color: el primario. Es la única decisión que tomo; el resto se "
     "calcula.",
     "clients/acme.yaml → primary", "Nada cambia todavía en el reporte."),
    (2, "Genero todo", "Un comando, cuatro salidas",
     "Un comando deriva todos los tonos, valida el contraste y escribe el tema, el Excel de tokens, las "
     "medidas de color y la documentación. Si algo no llega a AA, se detiene y lo dice.",
     "python build.py --client acme", "Aparece la carpeta out/acme con los cuatro archivos."),
    (3, "Subo el Excel", "Cambia lo enlazado por fx",
     "Reemplazo Tokens.xlsx en el Lakehouse y refresco el modelo. Las medidas de color leen el nuevo valor.",
     "Lakehouse → Files → Tokens.xlsx", "Cambian los elementos enlazados por fx: las barras y los KPI."),
    (4, "Aplico el tema", "Cambia todo lo demás",
     "Instalo el tema en el reporte, hago commit y sincronizo el espacio de trabajo con Actualizar todo.",
     "python build.py --client acme --apply ../reports/good", "Cambian textos, ejes, tablas y segmentaciones."),
    (5, "Limpio el reporte malo", "Del desorden al sistema",
     "Primero en ensayo, para ver qué quitaría. Después, con --out, a una copia, y comparo los dos reportes "
     "uno al lado del otro.",
     "python clean.py --client acme --report ../reports/bad", "El reporte desordenado adopta la marca."),
]

BENEFICIOS = [
    ("Mantenimiento", "¿Cuánto cuesta cambiar la marca?",
     "Reviso o pinto visual por visual, página por página, en cada reporte.",
     "Cambio un archivo, genero y todos los reportes lo heredan."),
    ("Coherencia", "¿Se ve igual en todas partes?",
     "Cada autor elige su azul, su fuente y su espaciado. Dos páginas parecen de empresas distintas.",
     "Lo mismo se ve igual en todas las páginas, reportes y autores."),
    ("Accesibilidad", "¿Se puede leer?",
     "El contraste se comprueba a ojo, si alguien se acuerda, y casi siempre después de publicar.",
     "El contraste se valida una vez, antes de publicar, para todo el sistema."),
    ("Velocidad", "¿Cuánto tarda un reporte nuevo?",
     "Empiezo de cero, copio formato de otro reporte y arrastro errores de uno a otro.",
     "El reporte nace con el aspecto correcto y yo me dedico a los datos."),
]

MODOS = [
    ("Ensayo", "Es lo que ocurre por defecto. Solo informa qué quitaría y qué dejaría. No escribe nada.",
     "python clean.py --client acme --report ../reports/bad"),
    ("Copia", "Escribe una versión limpia a otra carpeta. El original queda como estaba para poder comparar.",
     "… --out ../reports/bad-limpio"),
    ("Escritura", "Modifica el reporte en su sitio. Es la opción para cuando ya confío en el resultado.",
     "… --write"),
]

CIERRE = [
    ("Elige tres colores y una tipografía.", "Es la única decisión que hace falta tomar a mano. El resto se calcula."),
    ("Define los tokens y genera el tema.", "Un tema dibujado a mano es una copia que se desactualiza; uno generado se regenera."),
    ("Valida el contraste antes de publicar.", "Después de publicar, arreglarlo cuesta un reporte entero."),
    ("Enlaza con medidas lo que significa algo.", "El resto, déjalo al tema. Menos enlaces, menos mantenimiento."),
    ("Pasa el limpiador sobre lo que ya tienes.", "No hace falta empezar de cero para empezar a tener sistema."),
]

AGENDA = [("Qué es", 4), ("Por qué importa", 4), ("El limpiador", 6), ("Cómo se creó", 7),
          ("Qué tuve en cuenta", 5), ("Demo en vivo", 10), ("Qué llevarse", 4)]

TABLES = {
    "Capas": (["Orden", "Titulo", "Corto", "Texto", "SinEsto", "Ejemplo"], CAPAS),
    "Limpiador": (["Orden", "Titulo", "Corto", "Texto", "Nota", "Antes", "Despues"], LIMPIADOR),
    "Decisiones": (["Orden", "Titulo", "Corto", "Texto", "Porque", "Costo"], DECISIONES),
    "Pasos": (["Orden", "Titulo", "Corto", "Texto", "Comando", "Resultado"], PASOS),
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
TIERS = {}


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
    import collections
    TIERS.clear()
    TIERS.update(collections.Counter(r[3] for r in list(ws.iter_rows(values_only=True))[1:]))
    TIERS["_total"] = sum(TIERS.values())
    TIERS["_medidas"] = len(ids)


def C(name):
    return PALETTE[name]


CSS_COLORS = {"P": "Seed Brand Primary", "AC": "Seed Brand Accent", "HL": "Seed Brand Highlight",
              "TB": "Text Body", "TM": "Text Muted", "SS": "Surface Subtle", "OB": "Text OnBrand",
              "BS": "Border Subtle", "PO": "Sentiment Positive Base", "NE": "Sentiment Negative Base"}

CSS = """<style>
.d{font-family:'Segoe UI',Arial,sans-serif;color:{TB};line-height:1.35;box-sizing:border-box;padding:6px 10px}
.k{font-size:17px;letter-spacing:.14em;text-transform:uppercase;color:{AC};font-weight:700}
.h1{font-size:72px;line-height:1.05;font-weight:700;color:{P};margin:14px 0}
.h2{font-size:38px;font-weight:700;color:{P};margin:6px 0 10px}
.h3{font-size:28px;font-weight:700;color:{P};margin:0 0 8px}
.sub{font-size:28px;color:{TB};margin:6px 0 22px}
.lead{font-size:29px;color:{TB};margin:8px 0 6px}
.lead b{color:{P}}
.row{display:flex;gap:20px}
.card{flex:1;background:{SS};border-left:6px solid {AC};border-radius:8px;padding:18px 22px;animation:up .7s ease both}
.card b{display:block;font-size:28px;color:{P};margin-bottom:6px}
.card span{display:block;font-size:22px;color:{TB}}
.card em{display:block;font-style:italic;font-size:21px;color:{TM};margin:2px 0 12px}
.it{padding:12px 18px;border-radius:8px;margin-bottom:10px;background:{SS};color:{TB}}
.it b{display:block;font-size:26px}
.it i{display:block;font-style:normal;font-size:18px;opacity:.85}
.it.on{background:{P};color:{OB}}
.det{background:{SS};border-radius:10px;padding:24px 30px;flex:2.3;animation:up .5s ease both}
.det p{font-size:25px;margin:8px 0 14px}
.sec{margin:12px 0 4px;font-size:23px;color:{TB}}
.lab{display:block;font-size:15px;text-transform:uppercase;letter-spacing:.1em;font-weight:700;color:{AC};margin-bottom:2px}
.code{font-family:Consolas,monospace;font-size:21px;background:{P};color:{OB};padding:10px 14px;border-radius:6px;display:inline-block;margin-top:6px}
.ba{display:flex;gap:16px;margin-top:10px}
.ba div.bx{flex:1;border-radius:8px;padding:12px 16px;font-size:21px}
.bef{background:#FFFFFF;border:2px dashed {NE}}
.aft{background:#FFFFFF;border:2px solid {PO}}
.bef .lab{color:{NE}}
.aft .lab{color:{PO}}
.sw{height:84px;border-radius:10px;border:1px solid {BS};animation:up .8s ease both}
.cap{font-size:19px;margin-top:6px;color:{TB}}
.cap i{font-style:normal;font-family:Consolas,monospace;color:{TM}}
.bar{height:14px;border-radius:7px;margin:6px 0 14px;animation:grow 1.6s ease both}
.arrow{align-self:center;font-size:44px;color:{AC}}
.big{font-size:32px;font-weight:700;color:{P}}
.n{display:inline-block;flex:none;width:44px;height:44px;line-height:44px;text-align:center;border-radius:22px;background:{P};color:{OB};font-weight:700;font-size:24px;margin-right:16px}
.ck{display:flex;align-items:center;background:{SS};border-radius:8px;padding:9px 18px;margin-bottom:8px;animation:up .7s ease both}
.ck b{display:block;font-size:27px;color:{P}}
.ck span{display:block;font-size:21px}
.chips{display:flex;flex-wrap:wrap;gap:12px;margin-top:8px}
.chip{background:{SS};border-radius:22px;padding:8px 18px;font-size:21px;border:1px solid {BS}}
.chip b{color:{P}}
.stat{flex:1;text-align:center;background:{SS};border-radius:8px;padding:14px 10px}
.stat b{display:block;font-size:46px;color:{P};line-height:1}
.stat span{font-size:19px}
.two{display:flex;gap:20px}
.two>div{flex:1;border-radius:10px;padding:20px 26px;font-size:23px}
.two b{display:block;font-size:30px;margin-bottom:8px}
.neg{background:#FFFFFF;border:2px dashed {NE}}
.neg b{color:{NE}}
.pos{background:#FFFFFF;border:2px solid {PO}}
.pos b{color:{PO}}
.two li,.card li{margin:4px 0}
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


def selector_block(table, sections, list_sub=True):
    """Lista a la izquierda + detalle de la fila elegida a la derecha.

    sections: lista de (etiqueta|None, columna|None, clase) que se muestran bajo el titulo.
    """
    sel = "VAR sel = SELECTEDVALUE ( %s[Orden], 1 )\n\t\t\t" % table
    sub = ("<i>\" & %s[Corto] & \"</i>" % table) if list_sub else ""
    lista = ("VAR lista = CONCATENATEX ( ALL ( %s ), \"<div class='it\" & IF ( %s[Orden] = sel, \" on\", \"\" ) & \"'><b>\" "
             "& %s[Orden] & \". \" & %s[Titulo] & \"</b>%s</div>\", \"\", %s[Orden] )\n\t\t\t"
             % (table, table, table, table, sub, table))
    look = lambda col: "LOOKUPVALUE ( %s[%s], %s[Orden], sel )" % (table, col, table)
    detail = ["<div class='row'><div style='flex:1'>", E("lista"), "</div><div class='det'>",
              "<div class='h2'>", E(look("Titulo")), "</div><div class='lead' style='font-size:25px;margin:0 0 6px'>",
              E(look("Corto")), "</div><p>", E(look("Texto")), "</p>"]
    for label, col, cls in sections:
        detail += sec(look, label, col, cls)
    detail += ["</div></div>"]
    return sel + lista + "RETURN\n\t\t\t" + wrap(*detail)


def sec(look, label, col, cls):
    if cls == "code":
        return ["<div class='sec'><span class='lab'>%s</span><div class='code'>" % label, E(look(col)), "</div></div>"]
    if cls == "ba":
        return ["<div class='ba'><div class='bx bef'><span class='lab'>Antes</span>", E(look("Antes")),
                "</div><div class='arrow'>→</div><div class='bx aft'><span class='lab'>Después</span>",
                E(look("Despues")), "</div></div>",
                "<div class='sec'><span class='lab'>Ojo</span>", E(look(col)), "</div>"]
    return ["<div class='sec'><span class='lab'>%s</span>" % label, E(look(col)), "</div>"]


def swatch(name, label):
    return ["<div style='flex:1'><div class='sw' style='background:", C(name), "'></div><div class='cap'>",
            label, " <i>", C(name), "</i></div></div>"]


def measures():
    M = {}
    t = TIERS
    # 1 Portada
    chips = []
    for i, (n, m) in enumerate(AGENDA, 1):
        chips += ["<div class='chip'><b>%d</b> · %s · %d min</div>" % (i, n, m)]
    M["HTML Portada"] = wrap(
        "<div class='k'>Charla · Design Systems en Power BI</div>",
        "<div class='h1'>Mismos datos.<br>Dos reportes.<br>Uno se mantiene solo.</div>",
        "<div class='sub'>Decidir una vez cómo se ve todo, y que cada reporte lo herede.</div>",
        "<div class='bar' style='width:62%;background:", C("Seed Brand Primary"), "'></div>",
        "<div class='bar' style='width:44%;background:", C("Seed Brand Accent"), "'></div>",
        "<div class='bar' style='width:28%;background:", C("Seed Brand Highlight"), "'></div>",
        "<div class='row' style='margin-top:22px'>",
        "<div class='card'><b>Qué es</b><span>Un sistema de diseño explicado sin tecnicismos, con ejemplos de un reporte real.</span></div>",
        "<div class='card'><b>Cómo rescatar</b><span>Qué hago con un reporte que ya está desordenado, paso a paso.</span></div>",
        "<div class='card'><b>Cómo funciona el mío</b><span>Una fuente, un comando y todo el reporte cambia de marca. Y lo veremos en vivo.</span></div>",
        "</div>",
        "<div class='k' style='margin-top:22px'>Lo que vamos a ver</div>",
        "<div class='chips'>", *chips, "</div>")
    # 2 Qué es
    M["HTML Definicion"] = wrap(
        "<div class='k'>Qué es un sistema de diseño</div>",
        "<div class='lead'>Es el conjunto de <b>decisiones de aspecto que se toman una sola vez</b>: colores, tipografías, "
        "tamaños, espacios y la forma de cada componente. Y que cada reporte <b>hereda</b> en lugar de repetir.</div>",
        "<div class='lead' style='font-size:25px;color:", C("Text Muted"), "'>Piensa en la guía de estilo de una empresa. "
        "No dice cómo es cada folleto: dice cómo se ve cualquiera. Tiene cuatro capas; elige una.</div>")
    M["HTML Capas"] = selector_block(
        "Capas", [("Sin esto", "SinEsto", "txt"), ("Ejemplo", "Ejemplo", "code")])
    # 3 Por qué importa
    cards = []
    for ti, q, sin, con in BENEFICIOS:
        cards += ["<div class='card'><b>", ti, "</b><em>", q, "</em>",
                  "<span><span class='lab' style='color:", C("Sentiment Negative Base"), "'>Sin sistema</span>", sin, "</span>",
                  "<span style='margin-top:14px'><span class='lab' style='color:", C("Sentiment Positive Base"), "'>Con sistema</span>", con, "</span></div>"]
    M["HTML Beneficios"] = wrap(
        "<div class='k'>Por qué importa</div>",
        "<div class='lead'>Sin sistema, <b>cada cambio se paga muchas veces</b>: una por visual, una por página, una por reporte.</div>",
        "<div class='row' style='margin-top:14px'>", *cards, "</div>",
        "<div class='lead' style='margin-top:18px'>Con sistema, <b>decides una vez y heredas siempre</b>. Eso es todo lo que compras.</div>")
    # 4 El limpiador
    M["HTML LimpiadorIntro"] = wrap(
        "<div class='k'>El limpiador</div>",
        "<div class='lead'>¿Y si el reporte ya existe y está desordenado? El limpiador <b>quita el formato escrito a mano "
        "que el tema ya puede dar</b>. No toca datos ni medidas. Cinco pasos:</div>")
    M["HTML Limpiador"] = selector_block(
        "Limpiador", [("Antes → después", "Nota", "ba")], list_sub=False)
    modos = []
    for ti, tx, cmd in MODOS:
        modos += ["<div class='card' style='padding:12px 18px'><b style='font-size:25px'>", ti, "</b><span style='font-size:20px'>", tx, "</span><div class='code' style='font-size:17px;margin-top:4px'>", cmd, "</div></div>"]
    M["HTML Modos"] = wrap("<div class='row'>", *modos, "</div>")
    # 5 Cómo se creó
    M["HTML Flujo"] = wrap(
        "<div class='k'>Cómo se creó el mío</div>",
        "<div class='h2'>Una fuente produce todo</div>",
        "<div class='row'>",
        "<div class='card' style='flex:1.2'><b>1 · El archivo de la marca</b><span>Tres colores, una tipografía y "
        "una superficie. Ninguna otra decisión de color se toma a mano.</span><div class='code'>primary · accent · highlight</div></div>",
        "<div class='arrow'>→</div>",
        "<div class='card' style='flex:1.2'><b>2 · El build</b><span>Deriva las rampas de tonos, aplica los "
        "mínimos de contraste y se detiene si algo no pasa.</span><div class='code'>python build.py</div></div>",
        "<div class='arrow'>→</div>",
        "<div class='card' style='flex:2'><b>3 · Cuatro salidas</b><span>"
        "<b style='font-size:22px;display:inline'>Tema</b> para Power BI · "
        "<b style='font-size:22px;display:inline'>Excel de tokens</b> para el modelo · "
        "<b style='font-size:22px;display:inline'>Medidas DAX</b> de color · "
        "<b style='font-size:22px;display:inline'>Documentación</b> para el cliente.</span></div></div>",
        "<div class='row' style='margin-top:18px'>",
        "<div class='stat'><b>%d</b><span>tokens en total</span></div>" % t["_total"],
        "<div class='stat'><b>%d</b><span>derivados de las semillas</span></div>" % t["Derived"],
        "<div class='stat'><b>%d</b><span>medidas de color para fx</span></div>" % t["_medidas"],
        "<div class='stat'><b>3</b><span>colores que decido yo</span></div></div>",
        "<div class='h2' style='margin-top:20px'>Tres tipos de token</div>",
        "<div class='row'>",
        "<div style='flex:1'><div class='sw' style='background:", C("Seed Brand Primary"), "'></div>"
        "<div class='cap'><b>Semilla</b> · la decisión. La escribo yo. <i>", C("Seed Brand Primary"), "</i></div></div>",
        "<div class='arrow'>→</div>",
        "<div style='flex:1'><div class='sw' style='background:", C("Accent 500"), "'></div>"
        "<div class='cap'><b>Derivado</b> · el tono calculado a partir de la semilla. <i>", C("Accent 500"), "</i></div></div>",
        "<div class='arrow'>→</div>",
        "<div style='flex:1'><div class='sw' style='background:", C("Sentiment Negative Base"), "'></div>"
        "<div class='cap'><b>Semántico</b> · lo que significa: «negativo». <i>", C("Sentiment Negative Base"), "</i></div></div>",
        "</div>")
    # 6 Qué tuve en cuenta
    M["HTML Decisiones"] = selector_block(
        "Decisiones", [("Por qué lo decidí", "Porque", "txt"), ("Lo que me costó", "Costo", "txt")])
    # 7 Demo
    M["HTML Paleta"] = wrap(
        "<div class='k'>La paleta de la marca</div>",
        "<div class='row'>", *swatch("Seed Brand Primary", "Primario"),
        *swatch("Seed Brand Accent", "Acento"), *swatch("Seed Brand Highlight", "Resaltado"),
        *swatch("Sentiment Positive Base", "Positivo"), *swatch("Sentiment Negative Base", "Negativo"),
        *swatch("Sentiment Warning Base", "Aviso"), "</div>")
    M["HTML Pasos"] = selector_block(
        "Pasos", [("Comando", "Comando", "code"), ("Qué se ve", "Resultado", "txt")])
    # 8 Cierre
    ck = []
    for i, (ti, tx) in enumerate(CIERRE, 1):
        ck += ["<div class='ck' style='animation-delay:%.1fs'><span class='n'>%d</span><div><b>%s</b><span>%s</span></div></div>"
               % (i * 0.15, i, ti, tx)]
    M["HTML Checklist"] = wrap("<div class='k'>Qué llevarse</div>",
                               "<div class='h2'>Cinco cosas para empezar mañana</div>", *ck)
    M["HTML Contraste"] = wrap(
        "<div class='two'>",
        "<div class='neg'><b>Sin sistema</b><ul style='margin:0;padding-left:22px'>"
        "<li>Cada reporte inventa su aspecto.</li><li>Cambiar la marca es repintar a mano.</li>"
        "<li>Nadie sabe cuál es el azul correcto.</li></ul></div>",
        "<div class='pos'><b>Con sistema</b><ul style='margin:0;padding-left:22px'>"
        "<li>El reporte hereda el aspecto.</li><li>Cambiar la marca es cambiar un archivo.</li>"
        "<li>Lo que se publica ya cumple.</li></ul></div></div>",
        "<div class='big' style='margin-top:14px;text-align:center'>Decide una vez. Hereda siempre.</div>")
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
