# datavizsummit

Demo de Design System para Power BI con datos y marca ficticios ("Acme Seguros").

Presentada en The DataViz Factor Expert Summit (13/12/2026), etiqueta `charla-dvf-2026-12`. **Para volver a darla, empieza por [CHARLA.md](CHARLA.md)**: montaje desde cero, ensayo, guion de la demo y lecciones aprendidas.

## Estructura

| Carpeta | Contenido |
|---|---|
| `design-system/` | Generador DVF: un YAML por cliente produce tema, Excel de tokens, medidas DAX y documentación |
| `design-system/guia-interactiva.html` | Guía paso a paso interactiva (ábrela en el navegador) |
| `design-system/asistente.cmd` | Asistente de la demo: doble clic y ejecuta cada paso (build, tema, limpieza, git) con botones |
| `design-system/clients/acme.yaml` | Marca ficticia de la demo |
| `design-system/out/acme/` | Artefactos generados para Acme (no se editan a mano) |
| `data/` | Generador del dataset sintético de siniestros (`python data/generate_dataset.py`) |
| `datavizsummit/bueno/` | `AcmeSeguros.SemanticModel` (modelo TMDL con datos incrustados) y `AcmeSeguros.Report` (3 páginas, tema Acme) |
| `datavizsummit/presentacion/` | `AcmePresentacion.SemanticModel` y `AcmeSegurosPresentacion.Report`: apoyo visual de la charla (9 pestañas con el visual «HTML Content»), independiente de los demás |
| `datavizsummit/malo/` | `AcmeSegurosMalo.Report`: mismo contenido con formato manual disperso; con su propia copia del modelo (`AcmeSegurosMalo.SemanticModel`) |
| `scripts/` | `build_model.py`, `build_report.py` (reporte bueno), `make_bad_report.py` (reporte malo) |
| `tests/` | `expected.json` y `model-checks.dax` (consultas DAX de verificación) |
| `_brief/` | Especificaciones aprobadas (`report-spec.md`, `presentation-spec.md`) |

## Generar el tema de Acme

```bash
cd design-system
pip install -r requirements.txt
python build.py --client acme
```

Debe terminar con `RESULT: PASSED` en `out/acme/validation.log`.

## Regenerar modelo y reportes

```bash
python3 scripts/build_model.py        # modelo + tests/expected.json
python3 scripts/build_report.py       # reporte bueno
python3 scripts/build_presentation_model.py && python3 scripts/build_presentation.py   # presentación de la charla
python3 scripts/make_bad_report.py    # reporte malo (a partir del bueno)
```

## Estado

- [x] Generador DVF copiado, sin datos de clientes reales.
- [x] Marca Acme definida y tema validado.
- [x] Dataset sintético de seguros (74.478 siniestros, de 2024 a noviembre de 2026).
- [x] Modelo semántico y reporte bien organizado (generados y validados con `powerbi-report-author validate`).
- [x] Reporte mal diseñado; el limpiador lo detecta en ensayo (`clean.py --client acme --report datavizsummit/malo`).
- [x] Probado en Power BI Desktop y sincronizado por Git con el workspace de trial.
- [x] Charla presentada el 13/12/2026.
