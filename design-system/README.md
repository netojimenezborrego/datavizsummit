# DVF — Power BI Design System

One input file per client. Five generated artefacts. Nothing else is edited by hand.

This is the technical reference. For step-by-step instructions (in Spanish) see
[`../README.md`](../README.md).

```
pip install -r requirements.txt      # pyyaml, openpyxl - Python 3.11+
python build.py --client <slug>
```

The build exits with a non-zero code when the validator reports findings. The
artefacts are still written, so the log can be read.

---

## Pipeline

```
clients/<slug>.yaml          <- YOU EDIT THIS. Four colours and a typeface.
        |
        v
system/derivations.py        <- the graph: ramps + constraint solving
system/schema.yaml           <- which token goes to which JSON path
system/presets.yaml          <- style preset catalogue
system/template.html         <- design system template
system/valid_visuals.txt     <- whitelist of valid block names
system/cleaner.yaml          <- what the cleaner treats as appearance
        |
        v
out/<slug>/                  (generated; only real clients are kept in git)
  |- Main_Theme.json         -> applied in Power BI
  |- Tokens.xlsx             -> SharePoint -> model table -> fx
  |- tokens_measures.tmdl    -> colour measures for fx
  |- design-system.html      -> client-facing documentation
  `- validation.log          -> THIS IS WHERE THE REAL WORK IS
```

Two commands act on PBIP reports: `build.py --apply` installs the theme and `clean.py`
removes hand-made formatting. Both are described below.

**The rule that does not bend:** nothing inside `out/` is edited. It is regenerated
on every run. The workbook is an output, not an input — the most expensive
misunderstanding available here.

---

## Changing a colour

1. Edit a seed in `clients/<slug>.yaml`
2. `python build.py --client <slug>`
3. Read `validation.log`
4. Replace `Tokens.xlsx` on SharePoint and refresh the models — fx colours change
5. Run the build with `--apply <reports folder>` and publish — everything else changes

Steps 4 and 5 are independent. Step 4 needs neither Desktop nor a republish.

---

## The client file

Two tiers, on purpose.

**Part one** is what you edit: client name, three brand colours, the surface colour,
the typeface and the canvas scale. Ten lines at the top of the file.

**Part two** holds defaults that work: contrast targets, saturation falloff, the type
scale, sentiment seeds, output switches. Change them only with a reason, and write the
reason down, because everything downstream assumes them.

The build merges both tiers before anything else runs, so nothing further in the
system has to know which tier a value came from.

---

## The graph

Eight seeds: three brand colours, the surface, three sentiment colours and one warm
categorical. Everything else is computed.

**Luminosity ramps.** For accent, highlight and sentiment, hue and saturation are
inherited; only L steps, across 14 stops, and saturation falls off toward the ends.

**Neutrals.** The neutral ramp keeps only the *hue* of `brand.primary`, at a fixed low
saturation (`derivation.neutral_saturation`, 10 by default). Inheriting the brand's
saturation turned the "greys" violet with a royal blue and pink with a red.

**Reading text is neutral.** `text.body` and `text.muted` come from the neutral ramp.
Brand colour is kept for headings, links and surfaces. `derivation.body_from: accent`
restores accent-coloured body text for a client that wants it.

**Data palette.** `dataColors` holds 8 base families and three rows of variants. The
families are the brand colours, the optional `brand.secondary` and `categorical.warm`;
the remaining slots are generated at the hues furthest from the ones already taken.
Sentiment colours are not series colours and their hues are reserved, so a generated
family never reads as good or bad. Each base colour is shifted in L, by the minimum
needed, until it reaches `contrast.data` (3:1) on the canvas.

**Constraint-based derivation.** This is what makes the system work with any brand.
Instead of fixing a value, a contrast target is fixed:

```
instead of:  text.heading = primary at L=28%
the rule is: text.heading = primary, kept if it already reaches 7:1 on the page;
             otherwise shifted in L to the first value that does
```

Validated against four brands — blue, yellow, red, and a dark identity on `#1B1F24`.
All four produce themes that pass AA with no manual intervention. With the dark brand
the graph inverts the text on its own.

**`text_bearing_surface`.** A surface that carries text has to be able to hold it. An
accent at `#4C80B7` gives 4.13:1 against white and 4.21:1 against black: it fails on
both sides. The rule darkens the surface by the minimum needed until one extreme
passes. Without it, a brand-coloured button is inaccessible and nothing flags it.

---

## Style presets

Contract verified against a real PBIP (`visualContainer/2.12.0`).

**Declaration** — the preset name is a sibling key of `"*"`:

```json
"cardVisual": {
  "*":               { ... },
  "DVF KPI Primary": { ... }
}
```

**Assignment** — in the visual's own `visual.json`:

```json
"visual": {
  "visualContainerObjects": {
    "stylePreset": [
      { "properties": { "name": { "expr": { "Literal": {
            "Value": "'DVF KPI Primary'" } } } } }
    ]
  }
}
```

Three details that break it if missed:

- it lives in `visualContainerObjects`, **not** in `objects`
- the literal carries single quotes inside the string: `"'Outline'"`
- **Default is the absence of the key**, not the value `'Default'`

Fluent 2 names (`Outline`, `Transparent`, `Icon & Text`, `Data labels`, `Minimal`,
`Condensed`, `Tab`…) are reserved. All in-house presets carry the `DVF ` prefix.

The classic slicer **does not expose presets** in the format pane — verified in
Desktop, August 2026. Its variants are applied by direct replacement instead.

---

## Visual defaults

Beyond colours, the theme sets the starting format of the visuals that otherwise get
formatted by hand in every report. A new visual of these types needs no manual styling.

| Visual | What the theme sets |
|---|---|
| Slicer (classic) | Header on the brand surface, items and date inputs in body text at body size, client typeface, outline colour, visual background, no container title or border |
| Card (classic) | Callout and category label colour, size and typeface, visual background, 1 pt border with the standard radius |
| Card (new) | Value and label colour, size and typeface, tile outline colour |
| Shape | Brand fill, no outline, text in the on-brand colour at body size |

They live in `system/schema.yaml`. A value there is a colour token, a type level
(`body`, `card_callout`…), a dimensional token (`radius.large`, `stroke.thin`…),
`font.family`, or a literal written as `{value: …}`. An unknown token stops the build.

Inline formatting in a visual always wins over the theme: a visual that was formatted
by hand keeps its look until that formatting is reset.

---

## Cleaner

A theme only decides what a visual does not decide for itself. A report built by hand
carries colours, fonts and borders inside every `visual.json`, and those win. The
cleaner removes them so the theme takes over.

```
python clean.py --client <slug> --report <path>               # dry run: report only
python clean.py --client <slug> --report <path> --out <dir>   # cleaned copy
python clean.py --client <slug> --report <path> --write       # in place
```

`<path>` is one `*.Report` folder or a folder holding several. Nothing is written
without `--out` or `--write`. Run it on a branch and read the dry run first.

| Kind of visual | What happens |
|---|---|
| Data visuals — slicers, cards, tables, charts | Every appearance property is removed. They take the look the theme defines. |
| Decorative — shapes, text boxes, images, buttons | A property is removed only when it already equals the theme default. A red line stays red. |
| Custom visuals | Untouched: their property names follow no common rule. |

Never removed: anything bound through *fx*, content and behaviour (title text,
show/hide, slicer mode, display units), style presets, and colours set for one series
or one column (`--series` removes those too).

`--keep-type slicer` leaves a visual type alone; `--keep-object background` or
`--keep-object card.border` leaves one format object alone.

The log ends with what is still typed in by hand: colour literals left, text runs
inside text boxes — which no theme can reach — and the colours that are not in the
design system at all. That list is the manual work that remains.

The rules live in `system/cleaner.yaml` and work by allow-list: a property is removed
only if a rule says it is appearance.

---

## Base theme

The build emits `"baseTheme": "Fluent2-CY26SU08"`. It is a root property carrying a
release version, so it behaves like a dependency lock: if Microsoft changes the base,
your reports do not drift on their own.

Not yet confirmed in Desktop: the base theme a report actually uses is the one
registered in its `report.json`, and the reports in this repository run on classic
bases (`CY21SU02`, `CY24SU10`, `CY26SU05`), not on Fluent 2.

Power BI packages the base inside the PBIP, under
`StaticResources/SharedResources/BaseThemes/`. It is not a black box: it can be read,
diffed and audited — which is how the whitelist of valid block names was built.

The system leans on Fluent 2 for structure (padding, corners, shadows, states) and
overrides only identity. Every property left undeclared is one less to maintain.

---

## Validator

```
python system/validate.py <theme.json>
```

Six checks, and the first saves the most time:

1. **Block names** against the whitelist extracted from the real base theme. Power BI
   ignores invalid names silently. The previous theme carried nine of them.
2. **`baseTheme` declared.** Without it the report inherits whatever it happens to
   have selected.
3. **Data palette.** 32 `dataColors` (with fewer, Desktop auto-generates the
   remainder — 470 invented colours were observed in a real report), no repeated
   colour, and the first 8 at 3:1 or more on the page. Base colours too close to tell
   apart are reported as warnings: that is a brand decision, not something to correct.
4. **Single type family.**
5. **Text contrast**, grouped by root cause. Text only: gridlines, borders and shadows
   are excluded on purpose, because they are supposed to be low contrast.
6. **Root text colours and `textClasses`**, which every visual without an explicit
   style inherits.

Object and property names inside a block are **not** validated: there is no complete
list to check them against, and a base theme only shows the ones it happens to set.

---

## Colour measures

`tokens_measures.tmdl` is a TMDL script. Load the `Tokens_Import` sheet of
`Tokens.xlsx` as a table named `Tokens`, then paste the script into the TMDL view of
Power BI Desktop and apply it. It adds one hidden measure per **colour token** to that
table — seeds, ramps, text, surfaces, borders, states, sentiment and components —
grouped in display folders under `_Colours`. Any property with an *fx* button can be
bound to one of them through *Format by field value*.

Dimensional tokens (sizes, radii, spacing) are in the workbook but get no measure.

---

## One theme and one workbook per client

A colour reaches a report by two routes, and both come from the same build:

| Route | Covers | A change arrives when |
|---|---|---|
| `Tokens.xlsx` on SharePoint | every property bound through *fx* | the model refreshes |
| `Main_Theme.json` | everything else: series, text, defaults | the theme is replaced in the report |

So a colour change is: edit the client YAML, build, replace the workbook on SharePoint,
and push the theme to the client's reports in one go:

```
python build.py --client <slug> --apply <folder with the client's PBIP reports>
```

`--apply` finds every `*.Report` folder under the paths given. A report that already
has a custom theme gets that file replaced in place; one that has none gets the theme
copied in and registered in `report.json`. Nothing is applied if the validation has
findings, and visuals are never touched.

The workbook is never edited by hand: the next build would overwrite it and the theme
would stop matching it.

---

## Exceptions

An exception replaces a token while the graph is being built, so everything derived
from it follows: an exception on `text.body` also changes table values, slicer items,
axis titles and legends. An exception on a token the graph does not produce is kept
and reported as a warning.

---

## Design system HTML

14 sections, roughly 105 KB, generated per client. Three kinds of content:

- **Generated from tokens** — palette, ramps, ThemeDataColor map, typography, spacing,
  elevation, sentiment, components, presets, full token index, and the tier and
  contrast tables.
- **System prose** — IBCS, layout patterns, Fluent 2 foundation, rebranding guide,
  lessons learned. Identical for every client.
- **Mixed** — the architecture section carries a note that changes depending on
  whether the client's identity needed its selection surface adjusted.

---

## What the system does not do

- **It does not restyle text boxes.** The text inside a text box carries its own font
  and colour and no theme reaches it; the cleaner counts those runs but leaves them.
- **It does not change canvas aspect ratio.** 16:9 with `scale` for other resolutions.
  A ratio change is a redesign, not a rescale, and the build refuses by design.
- **It does not render.** Validation is structural. Opening Desktop is still required.

---

## Outstanding

- First import in Power BI Desktop: the theme, the visual defaults and the TMDL script
  have only been validated structurally
- `DVF IBCS Plan` fills bars with the page colour and sets no border
- Only 4 of the 10 type levels reach the theme (`textClasses`); axis, data label,
  subtitle and footnote sizes are computed but not emitted
- Radius, padding, shadow and spacing tokens are emitted only where `schema.yaml` uses
  them (card border)

- QA report: one page per visual type, one instance per preset
- Slicer variants: six are specified but the classic slicer takes no presets, so they
  need a direct-replacement path
- Confirm whether by-name colour references accept custom names or only the root
  structural keys that Fluent 2 uses
