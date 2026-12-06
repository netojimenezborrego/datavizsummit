#!/usr/bin/env python3
"""
DVF - Design system build.

    python build.py --client <slug>

Input:   clients/<slug>.yaml    (the only file edited by hand)
Output:  out/<slug>/            (nothing here is edited: it is regenerated)

The artefacts are siblings, not dependants. All of them come from the same
token graph. The workbook does NOT feed the JSON: both are emitted in
parallel from the graph.
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'system'))

import yaml
from derivations import build_graph, build_scale_tokens, scale_sizes, contrast
from validate import validate

ROOT = os.path.dirname(os.path.abspath(__file__))
SYS = os.path.join(ROOT, 'system')


def load(path):
    with open(path, encoding='utf-8-sig') as f:
        return yaml.safe_load(f)


def normalise(cfg):
    """
    Fold the two-tier client file into the shape the graph expects.

    PART ONE of the client YAML is written for a human editing four colours.
    PART TWO holds defaults. Everything below merges them into one structure so
    that the rest of the build never has to care which tier a value came from.
    """
    cfg.setdefault('seeds', {})
    cfg['seeds'].setdefault('brand', {})
    cfg['seeds'].setdefault('surface', {'base': '#FFFFFF'})
    cfg['seeds']['sentiment'] = cfg.pop('sentiment_seeds', None) or cfg['seeds'].get(
        'sentiment', {'negative': '#B34E4E', 'positive': '#308C9A',
                      'warning': '#E59F3B', 'positive_alt': '#4E9972'})
    cfg['seeds']['categorical'] = cfg.pop('categorical', None) or cfg['seeds'].get(
        'categorical', {'warm': '#C09B66'})

    ty = cfg.setdefault('typography', {})
    ty.setdefault('family', 'Calibri')
    if 'scale' not in ty:
        ty['scale'] = cfg.pop('typography_scale', None) or {
            'page_header': 22, 'subheader_1': 13, 'subheader_2': 12,
            'viz_title': 12, 'viz_subtitle': 11, 'body': 11,
            'data_label': 10, 'axis_label': 10, 'card_callout': 22, 'footnote': 9}

    cv = cfg.setdefault('canvas', {})
    cv.setdefault('base', '1920x1080')
    cv.setdefault('scale', 1.0)
    for k, v in (cfg.pop('canvas_detail', None) or {}).items():
        cv.setdefault(k, v)
    cv.setdefault('base_theme', 'Fluent2-CY26SU08')
    cv.setdefault('radius', 8)
    cv.setdefault('padding', {'left': 18, 'right': 15, 'top': 15, 'bottom': 15})

    cfg.setdefault('derivation', {})
    cfg['derivation'].setdefault('saturation_falloff', 0.45)
    cfg['derivation'].setdefault('saturation_floor', 9)
    cfg['derivation'].setdefault('neutral_saturation', 10)
    cfg['derivation'].setdefault('body_from', 'neutral')

    cfg.setdefault('contrast', {})
    for k, v in [('heading', 7.0), ('body', 4.5), ('muted', 4.5), ('on_brand', 4.5),
                 ('data', 3.0)]:
        cfg['contrast'].setdefault(k, v)
    cfg['contrast'].setdefault('enforce', True)

    if isinstance(cfg.get('sentiment'), str):
        cfg['sentiment'] = {'variant': cfg['sentiment']}
    cfg.setdefault('sentiment', {}).setdefault('variant', 'red-teal')
    cfg.setdefault('exceptions', [])
    cfg.setdefault('outputs', {})

    missing = [k for k in ('primary', 'accent', 'highlight')
               if not cfg['seeds']['brand'].get(k)
               or cfg['seeds']['brand'][k] == '#000000']
    if missing:
        raise SystemExit(
            'Client file is incomplete. Set these under seeds.brand: '
            + ', '.join(missing))
    return cfg


def solid(hexval):
    return {"solid": {"color": hexval}}


# --------------------------------------------------------------- theme JSON

def emit_theme(cfg, T, schema, presets, S=None):
    sizes = scale_sizes(cfg['typography']['scale'], cfg['canvas'].get('scale', 1.0))
    family = cfg['typography']['family']

    theme = {
        "name": cfg.get('theme_name') or f"{cfg['client']} DVF",
        "baseTheme": cfg['canvas'].get('base_theme', 'Fluent2-CY26SU08'),
    }

    # root structural colours
    for key, token in schema['root'].items():
        if token in T:
            theme[key] = T[token]

    # categorical palette
    theme['dataColors'] = cfg['_palette']

    # text classes: the 4 root classes only
    theme['textClasses'] = {}
    for cls, spec in schema['textClasses'].items():
        theme['textClasses'][cls] = {
            "fontSize": sizes[spec['size']],
            "fontFace": family,
            "color": T[spec['color']],
        }

    vs = {}

    # A schema value is a colour token, a type level (body, card_callout...),
    # a dimensional token (radius.large, stroke.thin...), font.family, or a
    # literal written as {value: ...}.
    numbers = dict(S or {})
    numbers.update(sizes)

    def prop_block(objname, props):
        entry = {}
        for prop, token in props.items():
            if isinstance(token, dict):
                entry[prop] = token.get('value')
            elif token in T:
                entry[prop] = solid(T[token])
            elif token == 'font.family':
                entry[prop] = family
            elif token in numbers:
                entry[prop] = numbers[token]
            else:
                raise SystemExit(f'schema.yaml: unknown token "{token}" at {objname}.{prop}')
        return [entry] if entry else []

    # explicit blocks
    for block, objs in schema['visualStyles'].items():
        b = {}
        for objname, props in objs.items():
            blk = prop_block(objname, props)
            if blk:
                b[objname] = blk
        if b:
            vs[block] = {"*": b}

    # filter pane: a client can keep Power BI's own colours (outputs.filter_pane: false)
    if not (cfg.get('outputs') or {}).get('filter_pane', True):
        for blk in ('outspacePane', 'filterCard'):
            vs.get('*', {}).get('*', {}).pop(blk, None)

    # chart blocks, all sharing the same property set
    for block in schema['chart_blocks']:
        b = vs.setdefault(block, {"*": {}})["*"]
        for objname, props in schema['chart_defaults'].items():
            blk = prop_block(objname, props)
            if blk:
                b.setdefault(objname, blk)

    # uniform typography on titles
    for block, variants in vs.items():
        star = variants['*']
        star.setdefault('title', [{}])
        star['title'][0].setdefault('fontFamily', family)
        star['title'][0].setdefault('fontSize', sizes['viz_title'])

    # presets
    for block, variants in (presets or {}).items():
        if block not in vs:
            vs[block] = {"*": {}}
        for pname, pdef in variants.items():
            entry = {}
            for objname, props in pdef.items():
                o = {}
                for prop, val in props.items():
                    if isinstance(val, str) and val in T:
                        o[prop] = solid(T[val])
                    elif isinstance(val, str) and val in sizes:
                        o[prop] = sizes[val]
                    else:
                        o[prop] = val
                if o:
                    entry[objname] = [o]
            if entry:
                vs[block][pname] = entry

    theme['visualStyles'] = vs
    return theme


# --------------------------------------------------------------- workbook

def emit_tokens_xlsx(path, T, origin, cfg, S=None):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment

    wb = Workbook()

    # Sheet 1: flat, for import into the semantic model and use with fx
    ws = wb.active
    ws.title = 'Tokens_Import'
    ws.append(['token_id', 'category', 'value', 'tier'])
    for c in ws[1]:
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor='3D5671')
    for k in sorted(T):
        cat = k.split('.')[0]
        tier = ('Global' if k.startswith('seed.') else
                'Alias' if cat in ('text', 'surface', 'border', 'state', 'grid',
                                   'shadow', 'divider') else
                'Component' if '.' in k and cat not in ('neutral', 'accent',
                                                        'highlight', 'sentiment')
                else 'Derived')
        ws.append([k, cat, T[k], tier])
    for k in sorted(S or {}):
        ws.append([k, k.split('.')[0], str((S or {})[k]), 'Scale'])
    ws.freeze_panes = 'A2'
    for col, w in zip('ABCD', (38, 14, 14, 12)):
        ws.column_dimensions[col].width = w

    # Sheet 2: human-readable, with a colour swatch and provenance
    ws2 = wb.create_sheet('Color Scheme')
    ws2.append(['Token', 'Swatch', 'Value', 'Origin / rule'])
    for c in ws2[1]:
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor='3D5671')
    for k in sorted(T):
        ws2.append([k, '', T[k], origin.get(k, '')])
        cell = ws2.cell(row=ws2.max_row, column=2)
        cell.fill = PatternFill('solid', fgColor=T[k].lstrip('#'))
    ws2.append([])
    ws2.append(['- dimensional tokens -'])
    for k in sorted(S or {}):
        ws2.append([k, '', str((S or {})[k]), origin.get(k, '')])
    ws2.freeze_panes = 'A2'
    for col, w in zip('ABCD', (38, 10, 12, 62)):
        ws2.column_dimensions[col].width = w

    # Sheet 3: typography
    ws3 = wb.create_sheet('Typography')
    ws3.append(['Level', 'pt (base)', 'pt (scaled)', 'px equivalent', 'Family'])
    for c in ws3[1]:
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor='3D5671')
    scale = cfg['canvas'].get('scale', 1.0)
    scaled = scale_sizes(cfg['typography']['scale'], scale)
    for k, v in cfg['typography']['scale'].items():
        ws3.append([k, v, scaled[k], round(scaled[k] * 4 / 3, 1),
                    cfg['typography']['family']])
    for col, w in zip('ABCDE', (22, 12, 15, 16, 16)):
        ws3.column_dimensions[col].width = w

    wb.save(path)


# --------------------------------------------------------------- tmdl

def emit_tmdl(path, T):
    """
    Colour measures for binding through fx (Format by field value).

    Written as a TMDL script: paste it into the TMDL view of Power BI Desktop
    and apply. It adds the measures to an existing table called Tokens, loaded
    from the Tokens_Import sheet of Tokens.xlsx (columns token_id, value).
    """
    # Every colour token gets a measure: anything fx can bind to should be
    # reachable from the workbook, so a colour is changed in one place.
    exposed = [k for k in T if isinstance(T[k], str) and T[k].startswith('#')]
    lines = ['createOrReplace', '', '\tref table Tokens', '']
    for k in sorted(exposed):
        parts = k.split('.')
        name = '_Color ' + ' '.join(part[:1].upper() + part[1:] for part in parts)
        folder = parts[0][:1].upper() + parts[0][1:]
        lines += [
            f'\t\t/// DVF token {k} - generated by the build, do not edit by hand.',
            f"\t\tmeasure '{name}' = LOOKUPVALUE(Tokens[value], Tokens[token_id], \"{k}\")",
            f'\t\t\tdisplayFolder: _Colours\\{folder}',
            '\t\t\tisHidden',
            '',
        ]
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    return len(exposed)


# --------------------------------------------------------------- html

def emit_html(path, cfg, T, origin, S, palette, presets):
    """
    Fill the template. Anything derivable from tokens is generated; anything
    that is knowledge (IBCS, lessons, layout patterns) is static prose in the
    template and does not vary by client.
    """
    import datetime
    from derivations import contrast, RADIUS_SCALE

    sizes = scale_sizes(cfg['typography']['scale'], cfg['canvas'].get('scale', 1.0))
    fam = cfg['typography']['family']
    scale = cfg['canvas'].get('scale', 1.0)

    def ink(bg):
        return '#FFFFFF' if contrast('#FFFFFF', bg) >= contrast('#1A1A1A', bg) else '#1A1A1A'

    def swatch(k, v=None, why=None):
        v = v or T[k]
        return (f'<div class="sw"><div class="chip" style="background:{v};color:{ink(v)}">{v}</div>'
                f'<div class="meta"><code>{k}</code><span>{why if why is not None else origin.get(k,"")}</span></div></div>')

    def table(headers, rows, widths=None):
        w = widths or [None] * len(headers)
        th = ''.join('<th%s>%s</th>' % (f" style='width:{x}'" if x else '', h)
                     for h, x in zip(headers, w))
        tr = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
        return f'<table><tr>{th}</tr>{tr}</table>'

    def dot(v):
        return f'<span style="display:inline-block;width:12px;height:12px;border-radius:3px;background:{v};vertical-align:-2px;margin-right:6px;border:1px solid rgba(0,0,0,.12)"></span>'

    # --- seeds
    seeds = ''.join(swatch(k) for k in sorted(T) if k.startswith('seed.'))

    # --- ramps
    ramps = ''
    for fam_name, label in [('neutral', 'Neutrals - from brand.primary'),
                            ('accent', 'Accent - from brand.accent'),
                            ('highlight', 'Highlight - from brand.highlight')]:
        keys = sorted([k for k in T if k.startswith(fam_name + '.')],
                      key=lambda k: k.split('.')[1], reverse=True)
        if not keys:
            continue
        cells = ''.join(
            f'<div style="flex:1;min-width:58px;background:{T[k]};color:{ink(T[k])};'
            f'padding:14px 4px;text-align:center;font-size:10px;font-family:var(--mono)">'
            f'{k.split(".")[1]}<br>{T[k]}</div>' for k in keys)
        ramps += f'<h4 style="font-size:12.5px;margin:14px 0 6px;opacity:.75">{label}</h4>'
        ramps += f'<div style="display:flex;border-radius:var(--r);overflow:hidden;border:1px solid var(--border)">{cells}</div>'

    # --- dataColors
    roles = cfg['_palette_roles']
    rows = []
    for i, c in enumerate(palette):
        if i < 8:
            role = f'base family - {roles[i]}'
        else:
            role = f'variant of {roles[i % 8]}'
        rows.append([f'<code>{i + 1}</code>', f'<code>ColorId {i + 2}</code>',
                     dot(c) + f'<code>{c}</code>', role])
    datacolors = table(['dataColors', 'In visual.json', 'Colour', 'Role'], rows,
                       ['110px', '140px', '170px', None])

    # --- typography
    rows = [[k, f'{v} pt', f'{sizes[k]} pt', f'{round(sizes[k]*4/3,1)} px']
            for k, v in cfg['typography']['scale'].items()]
    typerows = table(['Level', 'Base', f'Scaled x{scale}', 'px equivalent'],
                     rows, [None, '90px', '120px', '120px'])
    tc = []
    for cls, spec in [('callout', 'card_callout'), ('title', 'viz_title'),
                      ('header', 'subheader_1'), ('label', 'body')]:
        tok = {'callout': 'card.value.foreground', 'title': 'text.heading',
               'header': 'text.heading', 'label': 'text.body'}[cls]
        tc.append([f'<code>{cls}</code>', f'{sizes[spec]} pt', fam,
                   dot(T[tok]) + f'<code>{T[tok]}</code>'])
    textclasses = table(['Class', 'Size', 'Family', 'Colour'], tc)

    # --- canvas
    canvastable = table(['Setting', 'Value'], [
        ['System canvas', f"<code>{cfg['canvas']['base']}</code>"],
        ['Client scale', f'<code>×{scale}</code>'],
        ['Effective resolution', '<code>' + '×'.join(
            str(round(int(x) * scale)) for x in cfg['canvas']['base'].split('x')) + '</code>'],
        ['Base theme', f"<code>{cfg['canvas'].get('base_theme','')}</code>"],
        ['Standard radius', f"<code>{cfg['canvas'].get('radius')} pt</code>"],
    ], ['230px', None])

    spacing = table(['Token', 'Value', 'Usage'], [
        [f'<code>space.{n}</code>', f'{S[f"space.{n}"]} pt', u]
        for n, u in [('xs', 'minimum internal separation'), ('sm', 'between items in a group'),
                     ('md', 'between groups'), ('lg', 'between content blocks'),
                     ('xl', 'between sections'), ('xxl', 'page margins')]
        if f'space.{n}' in S], ['150px', '110px', None])

    padding = table(['Side', 'Value'], [
        [k.split('.')[1], f'{v} pt'] for k, v in sorted(S.items()) if k.startswith('padding.')],
        ['150px', None])

    # --- shadows
    shadowdemo = ''
    for tok in ['shadow2', 'shadow4', 'shadow8', 'shadow16', 'shadow28']:
        blur = S[f'{tok}.blur']; dist = S[f'{tok}.distance']; op = S[f'{tok}.keyOpacity']
        shadowdemo += (f'<div style="box-shadow:0 {dist}px {blur}px rgba(0,0,0,.{op:02d})">'
                       f'{tok}</div>')
    shadows = table(['Token', 'Blur', 'Offset Y', 'Key', 'Ambient', 'Usage'], [
        [f'<code>{t}</code>', f'{S[t+".blur"]} pt', f'{S[t+".distance"]} pt',
         f'{S[t+".keyOpacity"]}%', f'{S[t+".ambientOpacity"]}%', u]
        for t, u in [('shadow2', 'badges and chips'), ('shadow4', 'cards and containers - standard'),
                     ('shadow8', 'navigation pane, floating panels'),
                     ('shadow16', 'tooltips and callouts'), ('shadow28', 'side panels and drawers')]],
        ['110px', '80px', '90px', '70px', '80px', None])

    shadowon = table(['Background', 'Colour', 'Key layer', 'Ambient layer'], [
        [n, dot(T[tok]) + f'<code>{T[tok]}</code>',
         f'{S[f"shadow.on.{tok.split(chr(46))[1]}.key"]}%',
         f'{S[f"shadow.on.{tok.split(chr(46))[1]}.ambient"]}%']
        for n, tok in [('Page', 'surface.page'), ('Brand surface', 'surface.brand'),
                       ('Raised surface', 'surface.raised')]
        if f'shadow.on.{tok.split(".")[1]}.key' in S], ['190px', '190px', '110px', '120px'])

    # --- radii
    radiidemo = ''
    for n in ['small', 'medium', 'large', 'xlarge', 'circle']:
        v = S[f'radius.{n}']
        css = v if isinstance(v, str) else f'{v}px'
        radiidemo += f'<div style="border-radius:{css}">{v if isinstance(v,str) else str(v)+"pt"}</div>'
    radius = table(['Token', 'Value', 'Usage'], [
        [f'<code>radius.{n}</code>', str(S[f'radius.{n}']), u]
        for n, u in [('small', 'badges, tags, small indicators'),
                     ('medium', 'buttons, slicers, dropdowns'),
                     ('large', 'cards and containers - standard'),
                     ('xlarge', 'side panels, drawers, popovers'),
                     ('circle', 'avatars and circular indicators')]], ['170px', '100px', None])

    stroke = table(['Token', 'Value', 'Usage'], [
        [f'<code>stroke.{n}</code>', f'{S[f"stroke.{n}"]} pt', u]
        for n, u in [('thin', 'gridlines, dividers, internal separators'),
                     ('thick', 'card and container borders'),
                     ('thicker', 'accent bars on selection'),
                     ('thickest', 'focus rings and selected state')]], ['170px', '100px', None])

    # --- sentiment
    srows = []
    for name, label in [('positive', 'Positive ▲'), ('negative', 'Negative ▼'),
                        ('warning', 'Attention')]:
        base = T.get(f'sentiment.{name}.base')
        if not base:
            continue
        light = T.get(f'sentiment.{name}.100', base)
        srows.append([label, dot(base) + f'<code>{base}</code>',
                      dot(light) + f'<code>{light}</code>',
                      f'{contrast(base, T["surface.page"]):.2f}:1'])
    sentiment = table(['Scenario', 'Base', 'Light background', 'Contrast on page'], srows)

    # --- components
    comp = {}
    for k in sorted(T):
        p = k.split('.')[0]
        if p in ('slicer', 'table', 'card', 'axis', 'legend', 'tooltip', 'button'):
            comp.setdefault(p, []).append(k)
    components = ''
    for c, keys in comp.items():
        components += f'<h4 style="font-size:12.5px;margin:16px 0 6px;opacity:.75">{c}</h4>'
        components += table(['Token', 'Value', 'Origin'], [
            [f'<code>{k}</code>', dot(T[k]) + f'<code>{T[k]}</code>', origin.get(k, '')] for k in keys],
            ['260px', '170px', None])

    prows = []
    for block, variants in (presets or {}).items():
        for pname in variants:
            prows.append([f'<code>{block}</code>', f'<code>{pname}</code>',
                          ', '.join(variants[pname].keys())])
    presets_tbl = table(['Visual', 'Preset', 'Objects it defines'], prows, ['220px', '200px', None])

    # --- IBCS
    ibcs = table(['Scenario', 'Style', 'Token', 'Usage'], [
        ['AC - Actual', 'solid fill', dot(T['neutral.800']) + '<code>neutral.800</code>', 'current period'],
        ['PY - Previous year', 'light / hatched', dot(T['neutral.300']) + '<code>neutral.300</code>', 'year-on-year comparison'],
        ['PL - Plan', 'outline only', dot(T['surface.page']) + '<code>surface.page</code>', 'budget and targets'],
        ['FC - Forecast', 'light solid', dot(T['neutral.200']) + '<code>neutral.200</code>', 'forward-looking estimate'],
    ], ['170px', '140px', '200px', None])

    ibcschart = table(['Story the data tells', 'Recommended visual', 'Avoid'], [
        ['Time series / trend', 'vertical columns over time', 'lines with few points'],
        ['Ranking / comparison', 'horizontal bars', 'columns with long labels'],
        ['Part to whole', 'stacked bar or waterfall', 'pie or donut'],
        ['Variance analysis', 'grouped bars with a variance column', 'dual axis'],
        ['Composition change', 'waterfall / bridge', 'stacked area'],
        ['Correlation', 'scatter plot', 'radar'],
    ])

    fluenttable = table(['Aspect', 'Resolved by', 'Why'], [
        ['Padding, corners, base shadows', 'Fluent 2', 'shared structure, not identity'],
        ['Button states (hover, press)', 'Fluent 2', 'behaviour, not brand'],
        ['Titles and subtitles on', 'Fluent 2', 'platform convention'],
        ['Colour', 'the system', 'client identity'],
        ['Typography', 'the system', 'client identity'],
        ['Own presets', 'the system', 'in-house design decisions'],
        ['Canvas scale', 'the system', 'client-dependent'],
    ], ['260px', '130px', None])

    # --- 3-tier architecture table
    tiers = []
    for label, desc, examples in [
        ('Tier 1 — Global', 'Raw values. Do not change per client.',
         ['neutral.900', 'accent.500', 'sentiment.negative.600']),
        ('Tier 2 — Alias', 'Semantic roles. THIS is where rebranding happens.',
         ['text.heading', 'surface.brand', 'state.selected']),
        ('Tier 3 — Component', 'Specific application. Inherits from alias.',
         ['table.header.background', 'slicer.header.foreground', 'button.background']),
    ]:
        cells = ''
        for e in examples:
            v = T.get(e)
            cells += (f'<div style="margin-bottom:3px">{dot(v) if v else ""}'
                      f'<code>{e}</code>' + (f' {v}' if v else '') + '</div>')
        tiers.append([f'<strong>{label}</strong>', desc, cells])
    tiertable = table(['Tier', 'Role', 'Examples'], tiers, ['180px', '300px', None])

    # --- contrast targets actually applied
    ct = []
    for tok, target in [('text.heading', cfg['contrast']['heading']),
                        ('text.body', cfg['contrast']['body']),
                        ('text.muted', cfg['contrast']['muted']),
                        ('text.onBrand', cfg['contrast']['on_brand'])]:
        if tok not in T:
            continue
        bg = T['surface.brand'] if tok == 'text.onBrand' else T['surface.page']
        ct.append([f'<code>{tok}</code>', f'&ge; {target}:1',
                   dot(T[tok]) + f'<code>{T[tok]}</code>',
                   f'{contrast(T[tok], bg):.2f}:1', origin.get(tok, '')])
    contrasttable = table(['Token', 'Target', 'Resolved', 'Actual', 'Rule'],
                          ct, ['170px', '90px', '170px', '90px', None])

    # --- palette usage guidance
    pu = []
    for tok, usage in [
        ('seed.brand.primary', 'Headings, brand surfaces, first data series, button fill. Its hue tints the neutrals.'),
        ('seed.brand.accent', 'Interactive elements: selection, links, emphasis. Second data series.'),
        ('seed.brand.highlight', 'Sparing emphasis. Focus rings, callouts, a single highlighted series.'),
        ('seed.sentiment.positive', 'Favourable variance only. Never a series colour: it is not in dataColors.'),
        ('seed.sentiment.negative', 'Unfavourable variance only. Always paired with a symbol.'),
        ('seed.sentiment.warning', 'Thresholds and attention states.'),
        ('seed.categorical.warm', 'Contrast series when two families are not enough.'),
        ('seed.surface.base', 'Canvas and visual background. Drives the whole light/dark decision.'),
    ]:
        if tok in T:
            pu.append([dot(T[tok]) + f'<code>{tok.replace("seed.", "")}</code>',
                       f'<code>{T[tok]}</code>', usage])
    paletteuse = table(['Seed', 'Value', 'Where it is used'], pu, ['260px', '110px', None])

    # --- typography usage
    tu = []
    for level, usage in [
        ('page_header', 'Page title. One per page, top left.'),
        ('subheader_1', 'Section headings inside a page.'),
        ('subheader_2', 'Sub-section headings and group labels.'),
        ('viz_title', 'Visual titles. On by default under Fluent 2.'),
        ('viz_subtitle', 'Visual subtitles: units, filters applied, as-of dates.'),
        ('body', 'Table values, slicer items, general reading text.'),
        ('data_label', 'Values drawn on the plot area.'),
        ('axis_label', 'Axis tick labels.'),
        ('card_callout', 'The headline number on a KPI card.'),
        ('footnote', 'Sources, caveats, last-refresh stamps.'),
    ]:
        if level in sizes:
            tu.append([f'<code>{level}</code>', f'{sizes[level]} pt', usage])
    typeuse = table(['Level', 'Size', 'Where it is used'], tu, ['170px', '90px', None])

    # --- full index
    allrows = []
    for k in sorted(list(T) + list(S)):
        v = T.get(k, S.get(k))
        cell = (dot(v) + f'<code>{v}</code>') if isinstance(v, str) and v.startswith('#') else f'<code>{v}</code>'
        allrows.append([f'<code>{k}</code>', cell, origin.get(k, '')])
    tokens = table(['Token', 'Value', 'Origin / rule'], allrows, ['270px', '170px', None])

    # --- adjusted-surface note
    acc = T['seed.brand.accent']; sel = T.get('surface.selected', acc)
    if sel.upper() != acc.upper():
        tbs = (f'<div class="note warn"><strong>Applied in this identity.</strong> '
               f'<code>brand.accent</code> {acc} reaches neither 4.5:1 with light text '
               f'nor with dark text, so the selection surface resolved to '
               f'<code>{sel}</code>.</div>')
    else:
        tbs = ('<div class="note"><strong>Not needed in this identity.</strong> '
               f'<code>brand.accent</code> {acc} already carries text without '
               'adjustment.</div>')

    with open(os.path.join(SYS, 'template.html'), encoding='utf-8') as f:
        html = f.read()

    eff = '×'.join(str(round(int(x) * scale)) for x in cfg['canvas']['base'].split('x'))
    repl = {
        '{{CLIENT}}': cfg['client'], '{{VERSION}}': str(cfg.get('version', '')),
        '{{BASETHEME}}': cfg['canvas'].get('base_theme', ''),
        '{{CANVAS}}': f"{cfg['canvas']['base']} → {eff}",
        '{{FAMILY}}': fam, '{{DATE}}': datetime.date.today().isoformat(),
        '{{SLUG}}': cfg.get('_slug', ''),
        '{{PRIMARY}}': T['seed.brand.primary'], '{{HEADING}}': T['text.heading'],
        '{{BODY}}': T['text.body'], '{{SURFACE}}': T['surface.page'],
        '{{BORDER}}': T['border.default'], '{{SUBTLE}}': T['surface.subtle'],
        '{{POSITIVE}}': T['sentiment.positive.base'], '{{NEGATIVE}}': T['sentiment.negative.base'],
        '{{WARNING}}': T['sentiment.warning.base'],
        '{{C_HEADING}}': str(cfg['contrast']['heading']),
        '{{TBSNOTE}}': tbs, '{{SEEDS}}': seeds, '{{RAMPS}}': ramps,
        '{{DATACOLORS}}': datacolors, '{{TYPEROWS}}': typerows, '{{TEXTCLASSES}}': textclasses,
        '{{CANVASTABLE}}': canvastable, '{{SPACING}}': spacing, '{{PADDING}}': padding,
        '{{SHADOWDEMO}}': shadowdemo, '{{SHADOWS}}': shadows, '{{SHADOWON}}': shadowon,
        '{{RADIIDEMO}}': radiidemo, '{{RADIUS}}': radius, '{{STROKE}}': stroke,
        '{{SENTIMENT}}': sentiment, '{{COMPONENTS}}': components, '{{PRESETS}}': presets_tbl,
        '{{IBCS}}': ibcs, '{{IBCSCHART}}': ibcschart, '{{FLUENTTABLE}}': fluenttable,
        '{{TOKENS}}': tokens, '{{TIERTABLE}}': tiertable,
        '{{CONTRASTTABLE}}': contrasttable, '{{PALETTEUSE}}': paletteuse,
        '{{TYPEUSE}}': typeuse,
    }
    for a, b_ in repl.items():
        html = html.replace(a, b_)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)


# --------------------------------------------------------------- apply

def find_reports(paths):
    """Every PBIP report folder (*.Report with a definition/report.json) under the paths."""
    found = []
    for base in paths:
        if os.path.isfile(os.path.join(base, 'definition', 'report.json')):
            found.append(base)
            continue
        for dirpath, dirnames, _ in os.walk(base):
            for d in list(dirnames):
                full = os.path.join(dirpath, d)
                if d.endswith('.Report') and os.path.isfile(
                        os.path.join(full, 'definition', 'report.json')):
                    found.append(full)
                    dirnames.remove(d)
    return sorted(set(found))


def apply_theme(theme_path, report_dir, client):
    """
    Install the generated theme in one PBIP report.

    If the report already has a custom theme, that file is replaced in place and
    report.json is left untouched. Otherwise the theme is copied in and
    registered. Visuals are never modified: inline formatting still wins.
    """
    rj_path = os.path.join(report_dir, 'definition', 'report.json')
    with open(rj_path, encoding='utf-8-sig', newline='') as f:
        raw = f.read()
    rj = json.loads(raw)
    res_dir = os.path.join(report_dir, 'StaticResources', 'RegisteredResources')
    os.makedirs(res_dir, exist_ok=True)

    current = (rj.get('themeCollection') or {}).get('customTheme')
    if current and current.get('type') == 'RegisteredResources':
        name, action = current['name'], 'replaced'
    else:
        name = ''.join(ch if ch.isalnum() else '_' for ch in client).strip('_') + '_DVF.json'
        action = 'registered'
        tc = rj.setdefault('themeCollection', {})
        entry = {'name': name, 'type': 'RegisteredResources'}
        version = (tc.get('baseTheme') or {}).get('reportVersionAtImport')
        if version:
            entry = {'name': name, 'reportVersionAtImport': version,
                     'type': 'RegisteredResources'}
        tc['customTheme'] = entry
        packages = rj.setdefault('resourcePackages', [])
        pkg = next((p for p in packages if p.get('name') == 'RegisteredResources'), None)
        if pkg is None:
            pkg = {'name': 'RegisteredResources', 'type': 'RegisteredResources', 'items': []}
            packages.append(pkg)
        pkg['items'] = [i for i in pkg.get('items', []) if i.get('type') != 'CustomTheme']
        pkg['items'].append({'name': name, 'path': name, 'type': 'CustomTheme'})
        text = json.dumps(rj, indent=2, ensure_ascii=False)
        if '\r\n' in raw:
            text = text.replace('\n', '\r\n')
        with open(rj_path, 'w', encoding='utf-8', newline='') as f:
            f.write(text)

    with open(theme_path, 'rb') as src, open(os.path.join(res_dir, name), 'wb') as dst:
        dst.write(src.read())
    return action, name


# --------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--client', required=True)
    ap.add_argument('--out', default=None)
    ap.add_argument('--apply', nargs='+', metavar='PATH', default=None,
                    help='install the theme in every PBIP report (*.Report) found '
                         'under these folders; skipped if validation has findings')
    args = ap.parse_args()

    cfg = load(os.path.join(ROOT, 'clients', f'{args.client}.yaml'))
    cfg['_slug'] = args.client
    cfg = normalise(cfg)
    schema = load(os.path.join(SYS, 'schema.yaml'))
    presets = load(os.path.join(SYS, 'presets.yaml'))

    outdir = args.out or os.path.join(ROOT, 'out', args.client)
    os.makedirs(outdir, exist_ok=True)

    # 1. colour graph
    T, origin = build_graph(cfg)

    # 1b. dimensional tokens (shadow, radius, stroke, spacing)
    S, sorigin = build_scale_tokens(cfg, T)
    origin.update(sorigin)

    # 2. 32-colour palette
    from derivations import categorical_palette
    cfg['_palette'], cfg['_palette_roles'] = categorical_palette(
        cfg['seeds'],
        cfg['derivation'].get('saturation_falloff', 0.45),
        cfg['derivation'].get('saturation_floor', 9),
        T['surface.page'],
        cfg['contrast']['data'] if cfg['contrast']['enforce'] else 0)

    # 3. artefacts
    outs = cfg.get('outputs', {})
    made = []

    if outs.get('theme', True):
        theme = emit_theme(cfg, T, schema, presets, S)
        p = os.path.join(outdir, 'Main_Theme.json')
        with open(p, 'w', encoding='utf-8') as f:
            json.dump(theme, f, indent=2, ensure_ascii=False)
        made.append(p)
    else:
        theme = None

    if outs.get('tokens_import', True) or outs.get('color_scheme', True):
        p = os.path.join(outdir, 'Tokens.xlsx')
        emit_tokens_xlsx(p, T, origin, cfg, S)
        made.append(p)

    if outs.get('tmdl_measures', True):
        p = os.path.join(outdir, 'tokens_measures.tmdl')
        n = emit_tmdl(p, T)
        made.append(p)

    if outs.get('design_system', True):
        p = os.path.join(outdir, 'design-system.html')
        emit_html(p, cfg, T, origin, S, cfg['_palette'], presets)
        made.append(p)

    # 4. validation
    report = ''
    ok = True
    if theme:
        ok, report = validate(theme)
        p = os.path.join(outdir, 'validation.log')
        with open(p, 'w', encoding='utf-8') as f:
            f.write(report + '\n')
        made.append(p)

    print(f'client: {cfg["client"]}   colour tokens: {len(T)}   scale tokens: {len(S)}')
    for m in made:
        print('  ->', os.path.relpath(m, ROOT))
    if report:
        print()
        print(report)
    if not ok:
        # The artefacts are written either way, so the log can be read, but a
        # theme with findings must not be shipped by a script that ignores them.
        if args.apply:
            print('\nNOT applied to any report: the validation has findings.')
        sys.exit(1)

    if args.apply:
        if not theme:
            raise SystemExit('--apply needs outputs.theme: true')
        reports = find_reports(args.apply)
        print(f'\napplying to {len(reports)} report(s):')
        for r in reports:
            action, name = apply_theme(os.path.join(outdir, 'Main_Theme.json'), r, cfg['client'])
            print(f'  {action:10} {name}  ->  {r}')
        if not reports:
            print('  no *.Report folder with definition/report.json found')


if __name__ == '__main__':
    main()
