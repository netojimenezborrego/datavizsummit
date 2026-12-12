"""
DVF - Token derivation engine.

Turns the seeds in a client YAML into the full token graph.
Holds no client values of its own: rules only.

Two mechanisms:
  1. Luminosity ramps - hue and saturation inherited, L stepped.
  2. Constraint-based derivation - a contrast target is fixed and the
     luminosity that satisfies it is solved for. This is what makes the
     graph work with any brand, light or dark.
"""

import colorsys

# ---------------------------------------------------------------- color utils

def hex2hsl(h):
    h = h.lstrip('#')
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    return hh * 360, s * 100, l * 100


def hsl2hex(H, S, L):
    S = max(0.0, min(100.0, S))
    L = max(0.0, min(100.0, L))
    r, g, b = colorsys.hls_to_rgb((H % 360) / 360, L / 100, S / 100)
    return '#%02X%02X%02X' % (round(r * 255), round(g * 255), round(b * 255))


def luminance(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    l1, l2 = sorted([luminance(a), luminance(b)], reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def rgb_distance(a, b):
    a, b = a.lstrip('#'), b.lstrip('#')
    return sum((int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) ** 2 for i in (0, 2, 4)) ** 0.5


# ---------------------------------------------------------------- ramps

# 14 steps. Names follow the luminosity-scale convention: 900 = darkest,
# 025 = near-white. Independent of whether the brand is light or dark:
# 900 is ALWAYS the dark end.
RAMP_STEPS = [
    ('900', 20), ('800', 28), ('700', 34), ('600', 39), ('500', 45),
    ('400', 52), ('300', 58), ('250', 65), ('200', 75), ('150', 84),
    ('100', 90), ('075', 94), ('050', 96), ('025', 98),
]

SENTIMENT_STEPS = [('700', 38), ('600', 45), ('500', 52), ('400', 58),
                   ('200', 78), ('100', 95)]


def build_ramp(seed, steps, falloff=0.45, floor=9.0):
    """
    Generate a ramp from a seed.

    Saturation falls off as luminosity moves away from the seed, so the ends
    do not look muddy. falloff=0 keeps saturation flat; falloff=1 drives the
    ends close to grey.
    """
    H, S, L = hex2hsl(seed)
    out = {}
    for name, target_l in steps:
        sat = max(floor, S * (1 - falloff * abs(target_l - L) / 66.0))
        out[name] = hsl2hex(H, sat, target_l)
    return out


def build_neutral_ramp(seed, steps, saturation=10.0):
    """
    Neutral ramp: the hue of the brand colour, at a fixed low saturation.

    Neutrals must stay neutral whatever the brand is. Inheriting the seed's
    saturation turns them into a second brand ramp as soon as the primary is
    vivid (a royal blue gave violet "greys", a red gave pink ones). Only the
    hue is kept, so the greys still lean toward the identity.
    """
    H, S, _ = hex2hsl(seed)
    sat = min(S, saturation)
    return {name: hsl2hex(H, sat, target_l) for name, target_l in steps}


# ---------------------------------------------------------------- constraints

def lightest_passing(base, bg, target):
    """
    The lightest colour in the `base` family that still reaches `target`
    contrast over `bg`. Hue and saturation are preserved: it is still the
    brand colour, only shifted in luminosity.
    """
    H, S, _ = hex2hsl(base)
    for i in range(1000, -1, -1):
        c = hsl2hex(H, S, i / 10.0)
        if contrast(c, bg) >= target:
            return c
    return '#000000'


def darkest_passing(base, bg, target):
    """Same, walking toward the light end. Used over dark backgrounds."""
    H, S, _ = hex2hsl(base)
    for i in range(0, 1001):
        c = hsl2hex(H, S, i / 10.0)
        if contrast(c, bg) >= target:
            return c
    return '#FFFFFF'


def constrained(base, bg, target):
    """
    The main rule of the system.

    If the brand colour already meets the target it is kept untouched:
    identity wins as long as it is accessible. It is only adjusted when it
    fails, by the minimum needed, toward whichever side has headroom.
    """
    if contrast(base, bg) >= target:
        return base
    if luminance(bg) > 0.5:          # fondo claro -> oscurecer
        return lightest_passing(base, bg, target)
    return darkest_passing(base, bg, target)


def text_bearing_surface(base, target=4.5, light='#FFFFFF', dark='#1A1A1A'):
    """
    Adjust a surface until it CAN carry text.

    A brand colour can be perfect as decorative fill and still be unable to
    hold text: an accent at #4C80B7 gives 4.13:1 against white and 4.21:1
    against black - failing AA on both sides. The surface is darkened (or
    lightened) by the minimum needed until one of the two extremes passes.
    """
    if max(contrast(light, base), contrast(dark, base)) >= target:
        return base
    H, S, L = hex2hsl(base)
    for step in range(1, 1001):
        for cand in (hsl2hex(H, S, L - step / 10.0), hsl2hex(H, S, L + step / 10.0)):
            if max(contrast(light, cand), contrast(dark, cand)) >= target:
                return cand
    return base


def on_color(bg, target=4.5, light='#FFFFFF', dark='#1A1A1A'):
    """Text over a brand surface: pick whichever extreme contrasts best."""
    cl, cd = contrast(light, bg), contrast(dark, bg)
    if cl >= target and cl >= cd:
        return light
    if cd >= target:
        return dark
    return light if cl > cd else dark


# ---------------------------------------------------------------- 32 palette

def hue_distance(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


def categorical_palette(seeds, falloff, floor, surface='#FFFFFF', target=3.0):
    """
    32 dataColors: 8 base families (the ones actually used)
    followed by three rows of variants. If the theme declares fewer, Desktop
    invents the rest.

    Returns (palette, roles).

    The 8 families are the brand colours, the optional brand.secondary and
    categorical.warm; the remaining slots are generated at the hues furthest
    from everything already taken. Sentiment colours are NOT series colours:
    their hues are reserved, so a generated family never reads as good/bad.

    Every base colour is shifted in luminosity, by the minimum needed, until
    it reaches `target` contrast on the surface: a bar or a line that cannot
    be told from the page is not a series.
    """
    named = [('brand.primary', seeds['brand']['primary']),
             ('brand.accent', seeds['brand']['accent']),
             ('brand.highlight', seeds['brand'].get('highlight'))]
    if seeds['brand'].get('secondary'):
        named.append(('brand.secondary', seeds['brand']['secondary']))
    named.append(('categorical.warm', seeds['categorical']['warm']))

    families, roles = [], []
    for role, colour in named:
        if colour and colour.upper() not in [f.upper() for f in families]:
            families.append(colour)
            roles.append(role)

    light_bg = luminance(surface) > 0.5
    taken = [hex2hsl(f)[0] for f in families if hex2hsl(f)[1] > 5]
    reserved = [hex2hsl(v)[0] for v in seeds.get('sentiment', {}).values() if v]
    while len(families) < 8:
        occupied = taken + reserved
        hue = max(range(0, 360, 5),
                  key=lambda h: min([hue_distance(h, o) for o in occupied] or [360]))
        families.append(hsl2hex(hue, 55, 45 if light_bg else 62))
        roles.append('generated - free hue %d' % hue)
        taken.append(hue)

    families = [constrained(f, surface, target) for f in families]

    palette = list(families)
    sign = 1 if light_bg else -1          # on a dark canvas tints go darker
    for delta in (18, -12, 32):
        for f in families:
            H, S, L = hex2hsl(f)
            sat = max(floor, S * (1 - falloff * abs(delta) / 66.0))
            palette.append(hsl2hex(H, sat, max(8, min(94, L + sign * delta))))
    return palette[:32], roles


# ---------------------------------------------------------------- graph

def build_graph(cfg):
    """
    Input: the client YAML as a dict.
    Output: a flat token -> hex map, plus provenance metadata.
    """
    seeds = cfg['seeds']
    d = cfg['derivation']
    c = cfg['contrast']
    falloff = d.get('saturation_falloff', 0.45)
    floor = d.get('saturation_floor', 9)

    primary = seeds['brand']['primary']
    accent = seeds['brand']['accent']
    highlight = seeds['brand'].get('highlight', accent)
    surface = seeds['surface']['base']

    T = {}
    origin = {}

    # Client exceptions are applied AS the graph is built, not after it: every
    # token derived from an excepted one sees the client's value.
    exceptions = {ex['token']: ex for ex in cfg.get('exceptions', []) or []}

    def put(token, value, why):
        ex = exceptions.get(token)
        if ex:
            value, why = ex['value'], f"EXCEPTION: {ex.get('reason', 'no reason given')}"
        T[token] = value
        origin[token] = why

    # contrast.enforce: false -> colours are left as derived and the validator
    # reports what fails, instead of the graph correcting it.
    enforce = c.get('enforce', True)
    fix = constrained if enforce else (lambda base, bg, target: base)
    fix_surface = text_bearing_surface if enforce else (lambda base, target=4.5: base)
    light_bg = luminance(surface) > 0.5

    # --- seeds
    for group, items in seeds.items():
        for k, v in items.items():
            put(f'seed.{group}.{k}', v, 'seed')

    # --- ramps
    neutral_sat = d.get('neutral_saturation', 10)
    for n, v in build_neutral_ramp(primary, RAMP_STEPS, neutral_sat).items():
        put(f'neutral.{n}', v,
            f'hue of brand.primary, saturation <={neutral_sat}%, L={dict(RAMP_STEPS)[n]}')
    for n, v in build_ramp(accent, RAMP_STEPS, falloff, floor).items():
        put(f'accent.{n}', v, f'ramp from brand.accent at L={dict(RAMP_STEPS)[n]}')
    for n, v in build_ramp(highlight, RAMP_STEPS, falloff, floor).items():
        put(f'highlight.{n}', v, f'ramp from brand.highlight at L={dict(RAMP_STEPS)[n]}')

    variant = cfg.get('sentiment', {}).get('variant', 'red-teal')
    pos_key = 'positive_alt' if variant == 'red-green' else 'positive'
    sentiment_map = {
        'negative': seeds['sentiment']['negative'],
        'positive': seeds['sentiment'].get(pos_key, seeds['sentiment']['positive']),
        'warning': seeds['sentiment']['warning'],
    }
    for name, seed in sentiment_map.items():
        for n, v in build_ramp(seed, SENTIMENT_STEPS, falloff, floor).items():
            put(f'sentiment.{name}.{n}', v, f'ramp from sentiment.{name}')
        put(f'sentiment.{name}.base', seed, 'sentiment seed')

    # --- surfaces
    put('surface.page', surface, 'seed')
    put('surface.visual', T['surface.page'], 'same as surface.page')
    put('surface.raised', T['neutral.050'] if light_bg else T['neutral.800'],
        'one step of separation from the page')
    put('surface.brand', primary, 'brand.primary')
    put('surface.subtle', T['neutral.075'], 'neutral.075')
    page = T['surface.page']

    # --- text, constraint-solved
    # Reading text comes from the neutral ramp. Brand colour is for headings,
    # links and surfaces: a table set in the accent colour turns every figure
    # into an emphasis. derivation.body_from: accent restores the old rule.
    if d.get('body_from', 'neutral') == 'accent':
        body_base, body_why = accent, 'brand.accent'
    else:
        body_base = T['neutral.700'] if light_bg else T['neutral.100']
        body_why = 'neutral.700' if light_bg else 'neutral.100'
    muted_base = T['neutral.400'] if light_bg else T['neutral.250']
    muted_why = 'neutral.400' if light_bg else 'neutral.250'

    put('text.heading', fix(primary, page, c['heading']),
        f"brand.primary, constrained to >={c['heading']}:1 on surface.page")
    put('text.body', fix(body_base, page, c['body']),
        f"{body_why}, constrained to >={c['body']}:1 on surface.page")
    put('text.muted', fix(muted_base, page, c['muted']),
        f"{muted_why}, constrained to >={c['muted']}:1")
    put('text.onSubtle', fix(body_base, T['surface.subtle'], c['body']),
        f'{body_why}, constrained on surface.subtle')
    put('text.onRaised', fix(body_base, T['surface.raised'], c['body']),
        f'{body_why}, constrained on surface.raised')
    put('text.disabled', fix(T['neutral.300'], page, 3.0),
        'neutral.300 at >=3:1')
    put('text.onBrand', on_color(T['surface.brand'], c['on_brand']),
        "highest-contrast extreme over surface.brand")
    put('text.onAccent', on_color(accent, c['on_brand']), 'over brand.accent')
    put('text.link', fix(highlight, page, c['body']), 'brand.highlight at >=4.5:1')
    put('text.linkVisited', fix(T['highlight.700'], page, c['body']),
        f"highlight.700, constrained to >={c['body']}:1 on surface.page")

    # --- borders and structure (not text: non-textual or decorative targets)
    put('border.subtle', T['neutral.150'], 'neutral.150')
    put('border.default', T['neutral.200'], 'neutral.200')
    put('border.strong', T['neutral.300'], 'neutral.300')
    put('grid.line', T['neutral.100'], 'neutral.100 - decorative, no AA target')
    put('shadow.color', T['neutral.300'], 'neutral.300')
    put('divider.color', T['neutral.150'], 'neutral.150')

    # --- interaction
    put('state.hover', T['accent.150'], 'accent.150')
    put('state.selected', accent, 'brand.accent')
    put('surface.selected', fix_surface(accent, c['on_brand']),
        'brand.accent, adjusted until it can carry AA text')
    put('text.onSelected', on_color(T['surface.selected'], c['on_brand']),
        'highest-contrast extreme over surface.selected')
    put('state.pressed', T['accent.700'], 'accent.700')
    put('state.focus', highlight, 'brand.highlight')

    # --- components (what the schema maps into the JSON)
    put('slicer.header.background', T['surface.visual'], 'surface.visual - the header is a plain label, not a coloured band')
    put('slicer.header.foreground', T['text.heading'], 'text.heading')
    put('slicer.item.foreground', T['text.body'], 'text.body')
    put('slicer.item.background', T['surface.visual'], 'surface.visual')
    put('table.header.background', T['surface.brand'], 'surface.brand')
    put('table.header.foreground', T['text.onBrand'], 'text.onBrand')
    put('table.values.foreground', T['text.body'], 'text.body')
    put('table.grid.color', T['grid.line'], 'grid.line')
    put('card.value.foreground', T['text.heading'], 'text.heading')
    put('card.label.foreground', T['text.muted'], 'text.muted')
    put('axis.label.foreground', T['text.muted'], 'text.muted')
    put('axis.title.foreground', T['text.body'], 'text.body')
    put('legend.foreground', T['text.body'], 'text.body')
    put('tooltip.background', T['surface.raised'], 'surface.raised')
    put('tooltip.foreground', fix(T['text.heading'], T['surface.raised'], c['body']),
        'text.heading, constrained on tooltip.background')
    put('button.background', T['surface.brand'], 'surface.brand')
    put('button.foreground', T['text.onBrand'], 'text.onBrand')

    # --- client exceptions: they always win, and they stay flagged
    # An exception naming a token the graph does not produce is kept (it still
    # reaches the workbook and the HTML) but reported: it is usually a typo.
    for token in exceptions:
        if token not in T:
            put(token, None, '')
            print(f'WARNING: exception on unknown token "{token}" - nothing derives from it')

    return T, origin


def scale_sizes(sizes, factor, floor_pt=8):
    """
    Canvas-driven type scaling. pt is the unit of truth.
    Rounded to 0.5pt (Power BI accepts it) and never below the floor.
    """
    return {k: max(floor_pt, round(v * factor * 2) / 2) for k, v in sizes.items()}


# ========================================================== non-color tokens

# Fluent 2 shadow scale. Power BI has no native dual-layer shadow: the
# ambient layer is simulated by raising blur and lowering opacity.
SHADOW_SCALE = {
    'shadow2':  {'blur': 2,  'distance': 1,  'key': 14, 'ambient': 8},
    'shadow4':  {'blur': 4,  'distance': 2,  'key': 14, 'ambient': 8},
    'shadow8':  {'blur': 8,  'distance': 4,  'key': 14, 'ambient': 8},
    'shadow16': {'blur': 16, 'distance': 8,  'key': 14, 'ambient': 10},
    'shadow28': {'blur': 28, 'distance': 14, 'key': 18, 'ambient': 10},
}

RADIUS_SCALE = {'small': 2, 'medium': 4, 'large': 8, 'xlarge': 12, 'circle': '50%'}
STROKE_SCALE = {'thin': 1, 'thick': 2, 'thicker': 3, 'thickest': 4}
SPACING_BASE = 8
SPACING_STEPS = {'xs': 1, 'sm': 2, 'md': 3, 'lg': 4, 'xl': 5, 'xxl': 6}


def shadow_opacity(bg_hex):
    """
    Fluent 2 formula: shadow opacity depends on the luminosity of the
    background it falls on. A fixed shadow looks muddy over a dark
    background and invisible over a light one.

        L  = 0.2126*R + 0.7152*G + 0.0722*B     (0-255, sin gamma)
        S1 = round(42 - 0.116*L)
        S2 = round(34 - 0.090*L)
    """
    h = bg_hex.lstrip('#')
    r, g, b = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    L = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return max(4, round(42 - 0.116 * L)), max(3, round(34 - 0.090 * L))


def build_scale_tokens(cfg, T):
    """Dimensional tokens. They scale with the canvas, same as type."""
    out = {}
    origin = {}
    scale = cfg['canvas'].get('scale', 1.0)

    def put(k, v, why):
        out[k] = v
        origin[k] = why

    for name, spec in SHADOW_SCALE.items():
        put(f'{name}.blur', round(spec['blur'] * scale), f'Fluent 2 scale x{scale}')
        put(f'{name}.distance', round(spec['distance'] * scale), f'Fluent 2 scale x{scale}')
        put(f'{name}.keyOpacity', spec['key'], 'key layer')
        put(f'{name}.ambientOpacity', spec['ambient'], 'simulated ambient layer')

    for surf in ('surface.page', 'surface.brand', 'surface.raised'):
        if surf in T:
            s1, s2 = shadow_opacity(T[surf])
            put(f'shadow.on.{surf.split(".")[1]}.key', s1,
                f'luminosity formula over {T[surf]}')
            put(f'shadow.on.{surf.split(".")[1]}.ambient', s2,
                f'luminosity formula over {T[surf]}')

    radius_override = cfg['canvas'].get('radius')
    for name, v in RADIUS_SCALE.items():
        val = v
        if name == 'large' and radius_override:
            val = radius_override
        put(f'radius.{name}', val, 'corner radius taxonomy')

    for name, v in STROKE_SCALE.items():
        put(f'stroke.{name}', v, 'stroke weight')

    for name, mult in SPACING_STEPS.items():
        put(f'space.{name}', round(SPACING_BASE * mult * scale),
            f'{SPACING_BASE}pt grid x{mult}, canvas scale {scale}')

    pad = cfg['canvas'].get('padding', {})
    for side, v in pad.items():
        put(f'padding.{side}', round(v * scale), f'visual padding, canvas scale {scale}')

    return out, origin
