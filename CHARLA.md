# Repetir la charla

«¿Qué es un design system y por qué implementarlo en Power BI?» se presentó en The DataViz Factor Expert Summit el 13 de diciembre de 2026. Esta guía reúne lo necesario para volver a darla: qué hay, cómo montarlo desde cero, cómo ensayarla y lo que aprendí por el camino.

La versión que se presentó está guardada con la etiqueta **`charla-dvf-2026-12`**. Para volver a ella en cualquier momento:

```bash
git checkout charla-dvf-2026-12
```

---

## 1. Qué hay y dónde vive

Todo está en este repo, salvo una cosa: el `Tokens.xlsx` del Lakehouse, que se regenera con `build.py`.

| Pieza | Dónde | Se regenera con |
|---|---|---|
| Presentación (9 pestañas, sustituye a las diapositivas) | `datavizsummit/presentacion/` | `scripts/build_presentation_model.py` + `scripts/build_presentation.py` (el texto está en `scripts/presentation_content.py`) |
| Reporte bueno (Resumen, Detalle, Mantenimiento y 2 tooltips) | `datavizsummit/bueno/` | `scripts/build_report.py` |
| Modelo del reporte bueno | `datavizsummit/bueno/AcmeSeguros.SemanticModel` | `scripts/build_model.py` |
| Reporte malo (formato manual disperso) y su modelo | `datavizsummit/malo/` | `scripts/make_bad_report.py` (parte del bueno) |
| Datos sintéticos (74.478 siniestros, 2024 a nov. 2026) | incrustados en los modelos | `data/generate_dataset.py` |
| Design system: generador, validador y limpiador | `design-system/` (`build.py`, `clean.py`, `system/`) | — |
| Marca de la demo | `design-system/clients/acme.yaml` | — |
| Marcas de ejemplo (roja, amarilla, oscura) | `design-system/clients/example-*.yaml` | — |
| Tema, Excel de tokens, medidas y documentación | `design-system/out/acme/` | `python build.py --client acme` |
| Asistente de la demo | `design-system/asistente.cmd` (doble clic) | — |
| Excel de tokens en el servicio | Lakehouse `lh_acme_tokens` → `Files/Tokens.xlsx` | se sube a mano desde `design-system/out/acme/` |
| Pruebas del modelo | `tests/model-checks.dax`, `tests/expected.json` | `scripts/build_model.py` |
| Especificaciones | `_brief/` | — |

Workspace usado: `ws-neto-trial`, conectado por Git a `main` en la raíz (`/`).

---

## 2. Montarlo desde cero en otro workspace

1. **Workspace y Lakehouse.** Crea un workspace con capacidad Fabric (vale una de prueba) y, dentro, un Lakehouse llamado `lh_acme_tokens`. Apunta el ID del workspace y el del Lakehouse: salen en la URL.
2. **Apunta los modelos al Lakehouse nuevo.** En `scripts/build_model.py` cambia `WORKSPACE_ID` y `LAKEHOUSE_ID` y regenera:
   ```bash
   python scripts/build_model.py
   ```
   ```bash
   python scripts/build_report.py
   ```
   ```bash
   python scripts/make_bad_report.py
   ```
   O, sin regenerar, cambia los dos valores a mano en `expressions.tmdl` de `bueno` y de `malo`.
3. **Sube el Excel.** `design-system/out/acme/Tokens.xlsx` → Lakehouse → **Files** → Cargar.
4. **Conecta el workspace a Git.** Configuración del workspace → Control de código fuente → GitHub → este repo, rama `main`, carpeta `/`. Luego, **Actualizar todo**.
5. **Credenciales.** En la configuración de **AcmeSeguros** y **AcmeSegurosMalo** → Credenciales del origen de datos → OAuth2 con tu cuenta. Después, **Actualizar ahora** en los dos. La presentación no tiene orígenes externos y no lo necesita.
6. **Visual «HTML Content».** La presentación lo usa. Si el tenant bloquea los visuales personalizados, hay que permitirlo en el portal de administración.
7. **Comprueba.** Ejecuta las consultas de `tests/model-checks.dax` contra AcmeSeguros: todas deben dar OK.

---

## 3. Antes de la charla

**El día anterior**
- [ ] `git pull` en el equipo de la charla (`C:\GitHubs\datavizsummit`).
- [ ] El workspace está sincronizado (Control de código fuente sin cambios pendientes).
- [ ] Los dos modelos se actualizaron sin errores.
- [ ] El Excel del Lakehouse es el original (primario `#1F3A5F`).
- [ ] Ensayo completo con el asistente (sección 4) y vuelta a la base (sección 5).
- [ ] Etiqueta `base-demo` en el último commit:
  ```bash
  git tag -f -a base-demo -m "Base antes de la demo"
  ```
  ```bash
  git push -f origin base-demo
  ```

**Una hora antes**
- [ ] Desktop abierto con `datavizsummit/bueno/AcmeSeguros.pbip` y con la sesión iniciada.
- [ ] Navegador con tres pestañas: la presentación, el reporte bueno y el Lakehouse (Files).
- [ ] Asistente arrancado con doble clic en `design-system/asistente.cmd` («● Conectado» arriba a la derecha).
- [ ] Zoom del navegador y de PowerShell al 125–150 % para que se lea desde el fondo.

---

## 4. Guion de la demo

El asistente lleva cada paso y lo ejecuta con **▶ Ejecutar**. El orden que funcionó:

1. **El problema.** Abre el reporte malo y lanza el limpiador en ensayo: cuenta cuántos colores y fuentes hay escritos a mano.
2. **Un color.** En el asistente, cambia el primario (por ejemplo, a granate `#7A1F3D`) y genera. Debe salir `RESULT: PASSED`; enseña también la documentación generada.
3. **Primera vía, el Excel.** Sube `Tokens.xlsx` al Lakehouse y actualiza el modelo. Cambian los KPIs, las barras y las líneas (lo que va por Fx), pero no las cabeceras ni los títulos. Ese contraste es el mensaje.
4. **Segunda vía, el tema.** En Desktop: Vista → Temas → Buscar temas → `design-system\out\acme\Main_Theme.json`. Ahora cambia todo lo demás.
5. **Rescatar el malo.** Haz una copia limpia con tema y enséñala junto al original.
6. **Cierre.** Un archivo YAML, un comando y el reporte entero adopta la marca.

No publiques desde Desktop al workspace: crea conflictos con Git. Los cambios suben con commit, push y **Actualizar todo**.

---

## 5. Después: volver a la base

```bash
git revert --no-commit base-demo..HEAD
```

```bash
git commit -m "Vuelta a la base de la demo"
```

```bash
git push
```

Luego, en el servicio:
1. **Actualizar todo** en el workspace.
2. Sube de nuevo `design-system/out/acme/Tokens.xlsx` al Lakehouse, sobrescribiendo. El Excel no vuelve solo.
3. **Actualizar ahora** en AcmeSeguros y AcmeSegurosMalo.

Si no hiciste commit durante la demo, basta con `git restore .` en local y con los pasos 2 y 3.

---

## 6. Para la próxima

- **Fechas.** Los datos llegan a noviembre de 2026 y el año por defecto es 2026. Para una charla en 2027, desplaza las fechas en `data/generate_dataset.py`, cambia `DEFAULT_YEAR` en `scripts/build_report.py` y regenera el modelo y los reportes.
- **Otra marca.** Copia `design-system/clients/_template.yaml` a `clients/<nombre>.yaml`, cambia los colores semilla y ejecuta `build.py --client <nombre>`. Las marcas de ejemplo sirven para enseñar al público cómo cambia el sistema con una sola semilla.
- **Más corta.** Para 20 minutos, quédate con los pasos 2 y 4 de la demo (color y tema) y salta el Excel.
- **Contenido.** Cualquier cambio de texto de la presentación se hace en `scripts/presentation_content.py`; no edites el PBIR a mano.

---

## 7. Lecciones técnicas (PBIR y Fabric)

Cosas que costaron y conviene no redescubrir:

- **Medidas de color ocultas.** Las 116 medidas `_Color …` están en la tabla `Tokens` con `isHidden`, en la carpeta `_Colours`. No aparecen en el panel de campos ni en Fx hasta que activas «Ver ocultos».
- **Páginas de tooltip.** Necesitan `"type": "Tooltip"` en `page.json` y un `pageBinding.name` único por página. Si dos páginas comparten nombre, Fabric rechaza la importación del reporte.
- **Tarjeta (cardVisual) con referencia.** La etiqueta de referencia necesita el selector `dataViewWildcard` + `metadata` + `id` tanto en `referenceLabel` como en `referenceLabelValue`. El título personalizado de la referencia no se aplica: se ve el nombre de la medida.
- **Tendencia en la tarjeta.** Se usa el rol `TrendVisualCategory` y `trendVisualLibrary` (`show`, `chartType: line`). Necesita unos 230 px de alto. `chartMeasure` rompe la tarjeta y el color de línea por Fx no se aplica.
- **Tarjeta con varios valores.** Su disposición (columnas, orientación) no se aplica. En los tooltips uso una tarjeta por valor, en rejilla de dos columnas.
- **Sincronización de segmentaciones.** `syncGroup` va dentro de `visual`, con `groupName`, `fieldChanges` y `filterChanges`.
- **TMDL.** Un `formatString` con comillas va entre comillas y con las comillas internas duplicadas.
- **Tema desde Desktop.** Al importar un tema, Desktop lo guarda con otro nombre de archivo, puede dejar el anterior y reescribe muchos archivos del PBIP. Revisa `git status` antes del commit.
- **Copia limpia.** Para abrirla en Desktop hacen falta, a su lado, el `.SemanticModel` y el `.pbip` originales. La tabla `Tokens` pedirá iniciar sesión en el Lakehouse.
- **Validación.** `powerbi-report-author validate` da 51 errores conocidos en el tema; son aceptados y no afectan.
