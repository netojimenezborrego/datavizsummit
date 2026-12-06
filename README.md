# datavizsummit

Demo de Design System para Power BI con datos y marca ficticios ("Acme Seguros").

## Estructura

| Carpeta | Contenido |
|---|---|
| `design-system/` | Generador DVF: un YAML por cliente produce tema, Excel de tokens, medidas DAX y documentación |
| `design-system/guia-interactiva.html` | Guía paso a paso interactiva (ábrela en el navegador) |
| `design-system/clients/acme.yaml` | Marca ficticia de la demo |
| `design-system/out/acme/` | Artefactos generados para Acme (no se editan a mano) |
| `data/` | Generador del dataset sintético de siniestros (`python data/generate_dataset.py`) |
| `reports/bad/` | Reporte mal diseñado, generado a partir del bueno (pendiente) |
| `reports/good/` | Reporte bien organizado con el tema (pendiente) |

## Generar el tema de Acme

```bash
cd design-system
pip install -r requirements.txt
python build.py --client acme
```

Debe terminar con `RESULT: PASSED` en `out/acme/validation.log`.

## Estado

- [x] Generador DVF copiado, sin datos de clientes reales.
- [x] Marca Acme definida y tema validado.
- [x] Dataset sintético de seguros (50.000 siniestros, 2024-2025).
- [ ] Reporte bien organizado.
- [ ] Reporte mal diseñado y limpieza.
- [ ] Prueba en Power BI Desktop y publicación en el workspace de trial.
