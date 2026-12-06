#!/usr/bin/env python3
"""
DVF - Inline-format cleaner for PBIP reports.

    python clean.py --client <slug> --report <path>              # dry run
    python clean.py --client <slug> --report <path> --out <dir>  # cleaned copy
    python clean.py --client <slug> --report <path> --write      # in place

A theme only decides what a visual does not decide for itself: any colour,
font or border set by hand in a visual wins over it. This tool removes that
hand-made formatting from the visual.json files so the theme takes over.

Nothing is written unless --out or --write is given.

What it does, by kind of visual (system/cleaner.yaml):

  data visuals        slicers, cards, tables, charts... Every appearance
                      property is removed. They end up looking the way the
                      theme says, which is the point.

  decorative visuals  shapes, text boxes, images, buttons. Here the format IS
                      the design (a red line, a white panel), so a property is
                      removed only when it already equals the theme default.

What it never removes:

  - anything bound through fx (measures, rules, gradients)
  - content and behaviour: titles text, show/hide, slicer mode, units...
  - formatting scoped to one series or one column, unless --series is given
  - style presets, queries, filters, positions
  - custom visuals (their property names follow no common rule)
"""

import argparse
import collections
import glob
import json
import os
import re
import shutil
import sys

import yaml

ROOT = os.path.dirname(os.path.abspath(__file__))
SYS = os.path.join(ROOT, 'system')
SECTIONS = ('objects', 'visualContainerObjects')
HEX = re.compile(r'#[0-9A-Fa-f]{6}')


# ------------------------------------------------------------------ values

def literal(value):
    """The Python value of an inline literal, or None when it is not one."""
    try:
        raw = value['expr']['Literal']['Value']
    except (KeyError, TypeError):
        return None
    if raw in ('true', 'false'):
        return raw == 'true'
    if len(raw) >= 2 and raw[0] == "'" and raw[-1] == "'":
        return raw[1:-1]
    m = re.fullmatch(r'(-?\d+(?:\.\d+)?)[DLM]?', raw)
    return float(m.group(1)) if m else raw


def colour_expr(value):
    """The expression inside {"solid": {"color": ...}}, or None."""
    try:
        return value['solid']['color']
    except (KeyError, TypeError):
        return None


def theme_colour(expr, theme):
    """
    Hex of a ThemeDataColor reference. ColorId 0 is the theme background and 1
    the foreground; the data colours start at 2. Tints (Percent) are not
    resolved: they never equal a theme default.
    """
    try:
        ref = expr['expr']['ThemeDataColor']
    except (KeyError, TypeError):
        return None
    if ref.get('Percent'):
        return None
    i = ref.get('ColorId', -1)
    if i == 0:
        return theme.get('background', '#FFFFFF').upper()
    if i == 1:
        return theme.get('foreground', '#000000').upper()
    palette = theme.get('dataColors', [])
    return palette[i - 2].upper() if 2 <= i < len(palette) + 2 else None


def is_bound(value):
    """True when the value is computed from the model (fx), not typed in."""
    s = json.dumps(value)
    return any(k in s for k in ('"Measure"', '"Column"', '"Aggregation"', '"Conditional"',
                                '"FillRule"', '"linearGradient', '"SelectRef"'))


def plain(value, theme):
    """Comparable form of an inline value: hex, number, bool or string."""
    expr = colour_expr(value)
    if expr is not None:
        lit = literal(expr)
        if isinstance(lit, str) and HEX.fullmatch(lit):
            return lit.upper()
        return theme_colour(expr, theme)
    return literal(value)


def plain_theme(value):
    """Comparable form of a value as written in the theme JSON."""
    if isinstance(value, dict):
        c = value.get('solid', {}).get('color')
        return c.upper() if isinstance(c, str) and HEX.fullmatch(c) else None
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    return value


# ------------------------------------------------------------------ theme

def theme_default(theme, vtype, obj, prop, state):
    """What the custom theme sets for this property, or None if it sets nothing."""
    styles = theme.get('visualStyles', {})
    for block in (vtype, '*'):
        for entry in styles.get(block, {}).get('*', {}).get(obj, []):
            if entry.get('$id', 'default') == state and prop in entry:
                return plain_theme(entry[prop])
    return None


# ------------------------------------------------------------------ rules

class Rules:
    def __init__(self, cfg, args):
        self.decorative = set(cfg['decorative'])
        self.style_objects = set(cfg['style_objects'])
        self.style_props = re.compile('|'.join(f'(?:{p})' for p in cfg['style_properties']))
        self.keep_props = set(cfg['keep_properties'])
        self.keep_types = set(args.keep_type or [])
        self.keep_objects = set(args.keep_object or [])
        self.series = args.series

    def is_style(self, obj, prop, value):
        if prop in self.keep_props and obj not in self.style_objects:
            return False
        if obj in self.style_objects:
            return True
        if colour_expr(value) is not None:
            return True
        return bool(self.style_props.fullmatch(prop))


# ------------------------------------------------------------------ cleaning

def clean_visual(doc, theme, rules, stats):
    """Remove inline formatting from one visual.json document. Returns True if changed."""
    visual = doc.get('visual')
    if not isinstance(visual, dict):
        return False
    vtype = visual.get('visualType', '')
    if vtype in rules.keep_types:
        stats['kept_type'][vtype] += 1
        return False
    if vtype.startswith('PBI_CV_') or re.search(r'[0-9A-Fa-f]{32}', vtype):
        # Custom visuals name their properties however they like: a rule
        # written for the built-in visuals cannot be trusted on them.
        stats['custom'][vtype] += 1
        return False
    decorative = vtype in rules.decorative
    changed = False

    for section in SECTIONS:
        objects = visual.get(section)
        if not isinstance(objects, dict):
            continue
        for obj in list(objects):
            if obj == 'stylePreset' or obj in rules.keep_objects \
                    or f'{vtype}.{obj}' in rules.keep_objects:
                continue
            entries = objects[obj]
            for entry in list(entries):
                props = entry.get('properties')
                if not isinstance(props, dict):
                    continue
                selector = entry.get('selector') or {}
                scoped = 'data' in selector or 'metadata' in selector
                state = selector.get('id', 'default')
                for prop in list(props):
                    value = props[prop]
                    if not rules.is_style(obj, prop, value):
                        continue
                    if is_bound(value):
                        stats['bound'][vtype] += 1
                        continue
                    if scoped and not rules.series:
                        if colour_expr(value) is not None:
                            stats['series'][vtype] += 1
                        continue
                    if decorative:
                        mine = plain(value, theme)
                        if mine is None or scoped \
                                or mine != theme_default(theme, vtype, obj, prop, state):
                            continue
                        stats['redundant'][vtype] += 1
                    else:
                        stats['removed'][vtype] += 1
                    stats['by_property'][f'{vtype}.{obj}.{prop}'] += 1
                    del props[prop]
                    changed = True
                if not props:
                    entries.remove(entry)
            if not entries:
                del objects[obj]
        if not objects:
            del visual[section]
    return changed


def survey(doc, theme, tokens, stats):
    """Count what is still typed in by hand after cleaning."""
    visual = doc.get('visual') or {}
    vtype = visual.get('visualType', '')
    for section in SECTIONS:
        for obj, entries in (visual.get(section) or {}).items():
            for entry in entries:
                for prop, value in (entry.get('properties') or {}).items():
                    if obj == 'general' and prop == 'paragraphs':
                        runs = [r for p in value for r in p.get('textRuns', [])
                                if r.get('textStyle')]
                        stats['text_runs'][vtype] += len(runs)
                        for r in runs:
                            c = r['textStyle'].get('color')
                            if isinstance(c, str) and HEX.fullmatch(c) and c.upper() not in tokens:
                                stats['off_theme'][c.upper()] += 1
                        continue
                    expr = colour_expr(value)
                    lit = literal(expr) if expr is not None else None
                    if isinstance(lit, str) and HEX.fullmatch(lit):
                        stats['literal_left'][vtype] += 1
                        if lit.upper() not in tokens:
                            stats['off_theme'][lit.upper()] += 1


# ------------------------------------------------------------------ files

def read_json(path):
    with open(path, 'rb') as f:
        raw = f.read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    text = raw.decode('utf-8-sig')
    return json.loads(text), ('\r\n' if '\r\n' in text else '\n'), bom, text.endswith('\n')


def write_json(path, doc, newline, bom, final_newline):
    text = json.dumps(doc, indent=2, ensure_ascii=False)
    if final_newline:
        text += '\n'
    if newline != '\n':
        text = text.replace('\n', newline)
    with open(path, 'wb') as f:
        f.write((b'\xef\xbb\xbf' if bom else b'') + text.encode('utf-8'))


def find_reports(path):
    if os.path.isfile(os.path.join(path, 'definition', 'report.json')):
        return [path]
    found = []
    for dirpath, dirnames, _ in os.walk(path):
        for d in list(dirnames):
            full = os.path.join(dirpath, d)
            if d.endswith('.Report') and os.path.isfile(
                    os.path.join(full, 'definition', 'report.json')):
                found.append(full)
                dirnames.remove(d)
    return sorted(found)


def process(report, theme, tokens, rules, write):
    stats = collections.defaultdict(collections.Counter)
    files = sorted(glob.glob(os.path.join(
        glob.escape(report), 'definition', 'pages', '*', 'visuals', '*', 'visual.json')))
    for path in files:
        doc, newline, bom, final = read_json(path)
        stats['visuals'][(doc.get('visual') or {}).get('visualType', '(group)')] += 1
        if clean_visual(doc, theme, rules, stats):
            stats['files']['changed'] += 1
            if write:
                write_json(path, doc, newline, bom, final)
        survey(doc, theme, tokens, stats)
    return stats


# ------------------------------------------------------------------ report

def describe(report, stats, top):
    total = lambda k: sum(stats[k].values())
    out = [
        '=' * 68,
        f'REPORT  {report}',
        '=' * 68,
        f"visuals: {total('visuals')}    files that change: {stats['files']['changed']}",
        '',
        f"REMOVED - {total('removed') + total('redundant')} properties",
        f"  {total('removed'):6}  from data visuals (the theme now decides)",
        f"  {total('redundant'):6}  from decorative visuals (already equal to the theme)",
    ]
    removed = stats['removed'] + stats['redundant']
    if removed:
        out.append('  by visual type:')
        for t, n in removed.most_common():
            out.append(f'    {n:6}  {t}')
        out.append(f'  most frequent (top {top}):')
        for p, n in stats['by_property'].most_common(top):
            out.append(f'    {n:6}  {p}')
    out += [
        '',
        'KEPT ON PURPOSE',
        f"  {total('bound'):6}  bound through fx (measures, rules, gradients)",
        f"  {total('series'):6}  colours set for one series or column (--series removes them)",
    ]
    if stats['custom']:
        out.append(f"  {total('custom'):6}  custom visuals, left untouched")
    if stats['kept_type']:
        out.append(f"  {total('kept_type'):6}  visuals skipped with --keep-type")
    out += [
        '',
        'STILL TYPED IN BY HAND - review these',
        f"  {total('literal_left'):6}  colour literals left in visuals",
        f"  {total('text_runs'):6}  styled text runs inside text boxes (a theme cannot reach them)",
    ]
    if stats['off_theme']:
        n = sum(stats['off_theme'].values())
        out.append(f"  {n:6}  of those use {len(stats['off_theme'])} colours that are NOT in the design system:")
        for c, k in stats['off_theme'].most_common(top):
            out.append(f'    {k:6}  {c}')
    out.append('')
    return '\n'.join(out)


# ------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser(description='Remove inline formatting from PBIP reports.')
    ap.add_argument('--client', required=True, help='client slug; uses out/<slug>/Main_Theme.json')
    ap.add_argument('--report', required=True,
                    help='a *.Report folder, or a folder that contains several')
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--out', help='write a cleaned COPY of each report into this folder')
    mode.add_argument('--write', action='store_true', help='modify the reports in place')
    ap.add_argument('--keep-type', nargs='+', metavar='TYPE',
                    help='visual types to leave untouched, e.g. slicer')
    ap.add_argument('--keep-object', nargs='+', metavar='OBJECT',
                    help='format objects to leave untouched, e.g. background or card.border')
    ap.add_argument('--series', action='store_true',
                    help='also remove colours set for a single series or column')
    ap.add_argument('--top', type=int, default=15, help='rows shown in each ranking')
    args = ap.parse_args()

    theme_path = os.path.join(ROOT, 'out', args.client, 'Main_Theme.json')
    if not os.path.isfile(theme_path):
        raise SystemExit(f'No theme for "{args.client}". Run: python build.py --client {args.client}')
    with open(theme_path, encoding='utf-8-sig') as f:
        theme = json.load(f)
    tokens = {c.upper() for c in HEX.findall(json.dumps(theme))}
    with open(os.path.join(SYS, 'cleaner.yaml'), encoding='utf-8') as f:
        rules = Rules(yaml.safe_load(f), args)

    reports = find_reports(args.report)
    if not reports:
        raise SystemExit(f'No *.Report folder with definition/report.json under {args.report}')

    log = []
    for report in reports:
        target = report
        if args.out:
            target = os.path.join(args.out, os.path.basename(os.path.normpath(report)))
            if os.path.exists(target):
                raise SystemExit(f'{target} already exists. Choose an empty --out folder.')
            shutil.copytree(report, target)
        stats = process(target, theme, tokens, rules, write=bool(args.out or args.write))
        log.append(describe(report, stats, args.top))

    text = '\n'.join(log)
    print(text)
    if args.out:
        with open(os.path.join(args.out, 'cleaner.log'), 'w', encoding='utf-8') as f:
            f.write(text)
        print(f'cleaned copies written to {args.out}')
    elif args.write:
        print('reports modified in place')
    else:
        print('DRY RUN - nothing was written. Use --out <dir> or --write.')


if __name__ == '__main__':
    sys.exit(main())
