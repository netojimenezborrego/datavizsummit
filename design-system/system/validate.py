"""
DVF - Theme validator.

Six checks:
  1. Block names against a whitelist derived from the real base theme.
     Power BI silently ignores invalid names: the kind of failure that costs
     days precisely because it raises no error.
  2. baseTheme declared.
  3. Data palette: 32 colours, no duplicates, the 8 base colours visible on
     the page and distinguishable from one another.
  4. Single type family.
  5. Text contrast inside visualStyles. Text only: borders, gridlines and
     shadows are excluded on purpose - a gridline is SUPPOSED to be low
     contrast.
  6. Text contrast of the root colours and textClasses, which every visual
     without an explicit style inherits.
"""

import json
import re
import os

from derivations import contrast, rgb_distance

HERE = os.path.dirname(os.path.abspath(__file__))

# Properties that carry a text colour
FG_KEYS = {
    'fontColor', 'color', 'labelColor', 'titleFontColor', 'foreground',
    'valueFontColor', 'secLabelColor', 'secTitleColor', 'titleColor',
    'calloutValue', 'detailFontColor', 'actionFontColor',
}
# Properties that establish a background in their scope
BG_KEYS = {
    'background', 'backgroundColor', 'backgroundFillColor', 'fill',
    'fillColor', 'headerBackground', 'backColor', 'canvasColor',
}
# Paths that are NOT text even though they use a key from the list above.
# Without this filter the validator reports hundreds of false positives.
NON_TEXT = (
    'gridline', 'divider', 'border', 'outline', 'dropshadow', 'shadow',
    'background', 'backcolor', 'fill', 'connector', 'databar', 'shade',
    'linecolor', 'slider', 'markercolor', 'areacolor', 'stroke', 'glow',
    'grid', 'outspace', 'divider', 'wallpaper',
)


def load_valid_names():
    path = os.path.join(HERE, 'valid_visuals.txt')
    with open(path, encoding='utf-8') as f:
        return {ln.split('#')[0].strip() for ln in f if ln.split('#')[0].strip()}


def resolve_color(v, palette, roots=None):
    """
    Return the hex for a theme value.
    Resolves three forms: literal hex, ThemeDataColor{ColorId,Percent}, and
    a by-name reference to a root structural key - which is what Fluent 2
    uses internally ({"solid":{"color":"background"}}).
    """
    roots = roots or {}
    if isinstance(v, str):
        if re.fullmatch(r'#[0-9A-Fa-f]{6}', v):
            return v.upper()
        if v in roots and isinstance(roots[v], str) and roots[v].startswith('#'):
            return roots[v].upper()
        return None
    if isinstance(v, dict):
        inner = v.get('solid', {}).get('color', v.get('color'))
        if isinstance(inner, str):
            return resolve_color(inner, palette, roots)
        if isinstance(inner, dict):
            expr = inner.get('expr', {}).get('ThemeDataColor', {})
            if 'ColorId' in expr:
                # ColorId 0 is the theme background and 1 the foreground;
                # dataColors start at ColorId 2.
                i = expr['ColorId']
                if i == 0:
                    base = roots.get('background', '#FFFFFF').upper()
                elif i == 1:
                    base = roots.get('foreground', '#000000').upper()
                elif i - 2 < len(palette):
                    base = palette[i - 2].upper()
                else:
                    return None
                pct = expr.get('Percent')
                if pct:
                    from derivations import hex2hsl, hsl2hex
                    H, S, L = hex2hsl(base)
                    return hsl2hex(H, S, L + (L * pct if pct < 0 else (100 - L) * pct))
                return base
    return None


# Objects whose fill colour DOES define the background of the whole visual.
CONTAINER_BG_OBJECTS = {'fillCustom', 'fill', 'background', 'layout', 'visualContainer'}


def _scan_bg(node, palette, depth=0, roots=None):
    """Look for a background colour declared in the immediate children."""
    if depth > 2:
        return None
    if isinstance(node, dict):
        for k, v in node.items():
            if k in BG_KEYS:
                r = resolve_color(v, palette, roots)
                if r:
                    return r
        for v in node.values():
            if isinstance(v, (dict, list)):
                r = _scan_bg(v, palette, depth + 1, roots)
                if r:
                    return r
    elif isinstance(node, list):
        for item in node:
            r = _scan_bg(item, palette, depth + 1, roots)
            if r:
                return r
    return None


def check_contrast(theme, min_ratio=4.5):
    palette = theme.get('dataColors', [])
    roots = {k: v for k, v in theme.items() if isinstance(v, str) and v.startswith('#')}
    page_bg = theme.get('background', '#FFFFFF')
    findings = []

    def walk(node, path, bg):
        if isinstance(node, dict):
            local_bg = bg
            for k, v in node.items():
                if k in BG_KEYS:
                    r = resolve_color(v, palette, roots)
                    if r:
                        local_bg = r
            # Only objects that paint the container propagate their
            # background. columnHeaders/backColor is NOT the background of
            # values.
            for k, v in node.items():
                if k in CONTAINER_BG_OBJECTS and isinstance(v, (dict, list)):
                    found = _scan_bg(v, palette, roots=roots)
                    if found:
                        local_bg = found
            for k, v in node.items():
                full = f'{path}/{k}'
                if k in FG_KEYS and not any(t in full.lower() for t in NON_TEXT):
                    fg = resolve_color(v, palette, roots)
                    # Visual title and subtitle are drawn outside the
                    # container fill: they contrast against the page.
                    ref_bg = page_bg if '/title/' in full or '/subTitle/' in full else local_bg
                    local_bg = ref_bg
                    if fg and local_bg:
                        ratio = contrast(fg, local_bg)
                        if ratio < min_ratio:
                            findings.append((round(ratio, 2), full, fg, local_bg))
                walk(v, full, local_bg)
        elif isinstance(node, list):
            for item in node:
                walk(item, path, bg)

    for vis, variants in theme.get('visualStyles', {}).items():
        for variant, props in variants.items():
            prefix = vis if variant == '*' else f'{vis}[{variant}]'
            walk(props, prefix, page_bg)
    return findings


# Root keys Power BI uses as text colour on the page background.
ROOT_TEXT_KEYS = ('foreground', 'foregroundNeutralSecondary',
                  'foregroundNeutralTertiary', 'hyperlink', 'visitedHyperlink')
BASE_COLOURS = 8        # the first 8 dataColors: the series colours actually used
DATA_MIN_RATIO = 3.0    # WCAG 1.4.11, graphical objects
NEAR_DISTANCE = 40      # RGB distance under which two series read as one


def check_palette(theme):
    """Returns (duplicates, invisible, near_pairs, faint_variants)."""
    palette = [c.upper() for c in theme.get('dataColors', [])]
    bg = theme.get('background', '#FFFFFF')
    seen, dups = {}, []
    for i, c in enumerate(palette):
        if c in seen:
            dups.append((seen[c], i, c))
        else:
            seen[c] = i
    base = palette[:BASE_COLOURS]
    invisible = [(i, c, round(contrast(c, bg), 2)) for i, c in enumerate(base)
                 if contrast(c, bg) < DATA_MIN_RATIO]
    near = [(i, j, base[i], base[j]) for i in range(len(base))
            for j in range(i + 1, len(base))
            if base[i] != base[j] and rgb_distance(base[i], base[j]) < NEAR_DISTANCE]
    faint = sum(1 for c in palette[BASE_COLOURS:] if contrast(c, bg) < DATA_MIN_RATIO)
    return dups, invisible, near, faint


def check_root_text(theme, min_ratio=4.5):
    bg = theme.get('background', '#FFFFFF')
    found = []
    for k in ROOT_TEXT_KEYS:
        v = theme.get(k)
        if isinstance(v, str) and v.startswith('#') and contrast(v, bg) < min_ratio:
            found.append((round(contrast(v, bg), 2), k, v.upper(), bg))
    for cls, spec in (theme.get('textClasses') or {}).items():
        v = spec.get('color')
        if isinstance(v, str) and v.startswith('#') and contrast(v, bg) < min_ratio:
            found.append((round(contrast(v, bg), 2), f'textClasses/{cls}', v.upper(), bg))
    return found


def validate(theme, base_theme=None):
    log = []
    ok = True
    valid = load_valid_names()

    log.append('=' * 68)
    log.append('DVF - VALIDATION REPORT')
    log.append('=' * 68)
    log.append(f"theme: {theme.get('name')}   baseTheme: {theme.get('baseTheme', 'NOT DECLARED')}")
    log.append('')

    # 1. names
    bad = sorted(set(theme.get('visualStyles', {})) - valid)
    log.append(f'[1] BLOCK NAMES - {len(theme.get("visualStyles", {}))} declared')
    if bad:
        ok = False
        log.append(f'    FAIL: {len(bad)} unrecognised names (Power BI ignores them silently)')
        for b in bad:
            log.append(f'      - {b}')
    else:
        log.append('    OK: all names are valid')
    log.append('')

    # 2. baseTheme
    log.append('[2] BASE THEME')
    if theme.get('baseTheme'):
        log.append(f"    OK: pinned to {theme['baseTheme']}")
    else:
        ok = False
        log.append('    FAIL: no baseTheme. The report will inherit whichever base it')
        log.append('          happens to have selected, with no control or reproducibility.')
    log.append('')

    # 3. palette
    n = len(theme.get('dataColors', []))
    dups, invisible, near, faint = check_palette(theme)
    log.append(f'[3] DATA PALETTE - {n} colours')
    if n < 32:
        log.append(f'    WARNING: with {n} colours Power BI auto-generates the rest.')
        log.append('             470 invented colours were observed in a real report.')
    else:
        log.append(f'    OK: {n} colours, no auto-generation')
    if dups:
        ok = False
        log.append(f'    FAIL: {len(dups)} repeated colours - two series will look the same')
        for i, j, c in dups:
            log.append(f'      - dataColors[{j}] repeats dataColors[{i}]  {c}')
    else:
        log.append('    OK: no repeated colours')
    if invisible:
        ok = False
        log.append(f'    FAIL: {len(invisible)} base colours below {DATA_MIN_RATIO}:1 on the page')
        for i, c, r in invisible:
            log.append(f'      - dataColors[{i}]  {c}  {r}:1')
    else:
        log.append(f'    OK: the first {BASE_COLOURS} colours reach {DATA_MIN_RATIO}:1 on the page')
    for i, j, a_, b_ in near:
        log.append(f'    WARNING: dataColors[{i}] {a_} and dataColors[{j}] {b_} are hard to tell apart')
    if faint:
        log.append(f'    note: {faint} variants (after the first {BASE_COLOURS}) are tints below '
                   f'{DATA_MIN_RATIO}:1 - fills only, not lines or small marks')
    log.append('')

    # 4. typography
    fams = sorted(set(re.findall(r'"fontFamily":\s*"([^"]+)"', json.dumps(theme))))
    tcs = theme.get('textClasses', {})
    log.append('[4] TYPOGRAPHY')
    log.append(f'    families in use: {", ".join(fams) if fams else "(none declared)"}')
    if len(fams) > 1:
        ok = False
        log.append('    FAIL: more than one type family in the theme')
    log.append(f'    textClasses: {", ".join(tcs) if tcs else "(none)"}')
    log.append('')

    # 5. contrast
    findings = check_contrast(theme)
    log.append(f'[5] TEXT CONTRAST - {len(findings)} below 4.5:1')
    if findings:
        grouped = {}
        for ratio, path, fg, bg in findings:
            grouped.setdefault((fg, bg, ratio), []).append(path)
        log.append(f'    {len(grouped)} distinct root causes:')
        for (fg, bg, ratio), paths in sorted(grouped.items(), key=lambda x: -len(x[1])):
            sev = 'CRITICAL' if ratio < 3 else 'AA'
            log.append(f'      {len(paths):4}x  {ratio:5.2f}:1  [{sev}]  {fg} on {bg}')
            log.append(f'            e.g. {paths[0]}')
        ok = False
    else:
        log.append('    OK: no text below AA')
    log.append('')

    # 6. root colours and text classes
    root = check_root_text(theme)
    log.append(f'[6] ROOT TEXT COLOURS - {len(root)} below 4.5:1')
    if root:
        ok = False
        for ratio, key, fg, bg in root:
            log.append(f'      {ratio:5.2f}:1  {key}  {fg} on {bg}')
    else:
        log.append('    OK: root colours and textClasses reach AA on the page')
    log.append('')

    log.append('=' * 68)
    log.append('RESULT: ' + ('PASSED' if ok else 'FINDINGS'))
    log.append('=' * 68)
    return ok, '\n'.join(log)


if __name__ == '__main__':
    import sys
    with open(sys.argv[1], encoding='utf-8-sig') as f:
        t = json.load(f)
    ok, report = validate(t)
    print(report)
    sys.exit(0 if ok else 1)
