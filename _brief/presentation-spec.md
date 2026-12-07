# Report Spec: Presentación (apoyo visual de la charla)

> Estado: **9 pestañas**, un único visual HTML por pestaña, sin segmentaciones (resalte con :hover); portada con el título de la charla y el ponente; paleta de la plantilla del evento solo en portada y cierre. El visual HTML es `htmlContent443BE3AD55E043BF878BED274D3A6865` (confirmado con el `report.json` de Desktop); su rol de datos es `content` (confirmado con Desktop).

## Report identity
- Report name: Acme Seguros - Presentación
- Semantic model: **AcmePresentacion** (propio e independiente; solo contenido de la charla, sin Tokens, sin Lakehouse y sin credenciales)
- Audience: asistentes a la charla de 40 min sobre Design Systems en Power BI (analistas y responsables de negocio)
- Primary purpose: sustituir las diapositivas; explicar qué es un sistema de diseño, por qué importa, cómo funciona el limpiador, cómo se creó el mío y qué tuve en cuenta, y lanzar la demo en vivo
- Delivery target: PBIP en `datavizsummit/presentacion/AcmeSegurosPresentacion.Report`, commit a `main`, sincronización con `ws-neto-trial` por Git (la hace el usuario)
- Restricción de contenido: ninguna mención a AXA ni a sus modelos; el repositorio es privado y no se enlaza

## Semantic model binding
- Entry mode: Local Model, propio
- Model name: AcmePresentacion
- connectionString: byPath `../AcmePresentacion.SemanticModel` (carpeta hermana)
- Decisión del usuario: la presentación es solo un apoyo visual (como un PowerPoint); no explica cómo funciona y **no necesita que los colores cambien con los tokens**. Los colores salen del Design System al generar y quedan fijos
- Sin refresh de datos externos: todo va incrustado, no hay credenciales que configurar

## Estado de dependencias

| Dependencia | Estado |
|---|---|
| Visual HTML personalizado | **Bloqueante.** Hace falta el GUID real del visual (p. ej. «HTML Content» de AppSource). No se adivina: el usuario añade el visual en Desktop a un reporte vacío, guarda y me pasa el `visualType`/`publicCustomVisuals` que persiste, o me da el `.pbiviz` |
| Tenant permite visuales personalizados | Sin verificar (lo confirma el usuario al añadirlo) |
| Power BI Desktop / Bridge | En el equipo del usuario. Aquí solo hay capturas del servicio con la CLI |
| CLI `powerbi-report-author` | Instalada (0.5.0) |
| Reporte de referencia | `datavizsummit/bueno` (tema Acme) |

## Narrative
- Core story: un sistema de diseño es decidir una vez y heredar siempre; lo demuestro con mi propio reporte
- Audience promise: al salir, sabrán qué es, por qué importa, cómo se limpia un reporte desordenado y cómo empezar mañana
- Key questions answered:
  - ¿Qué es un sistema de diseño?
  - ¿Por qué pagarlo?
  - ¿Cómo se rescata un reporte que ya está desordenado?
  - ¿Cómo se construyó el mío y qué decisiones difíciles tomé?

## Voz y tono (acorde a cómo escribe el usuario)
- Primera persona del singular («construí», «me pareció», «la idea es»), directo y cercano, sin jerga corporativa
- Frases cortas, una idea por pantalla, poco texto (se lee a distancia en una sala)
- Ejemplos de estilo (se afinan con el usuario antes de generar):
  - Portada: «Mismos datos. Dos reportes. Uno se mantiene solo.»
  - Qué es: «Un sistema de diseño es decidir una vez cómo se ve todo y que el reporte lo herede.»
  - Limpiador: «No toca tus datos ni tus medidas. Solo quita el formato que el tema ya puede dar.»

## Design identity
- Tone: el del Design System de Acme (superficie blanca, azul marino, acento azul, resaltado naranja escaso); el reporte es en sí mismo la prueba de que el sistema funciona
- Signature: bloques HTML con la paleta de Acme tomada del Design System al generar (valores fijos)
- Brownfield delta: no aplica

## Page plan (9 pestañas, 40 min; tras la aprobación)
1. **Portada** (2 min). Archetype: Narrative. Título animado, subtítulo y las tres promesas de la charla. HTML: bloque hero con CSS. Sin capturas.
2. **Qué es un sistema de diseño** (4 min). Archetype: Narrative. Una frase y las cuatro capas (tokens, tema, presets, reglas). Segmentación en mosaico para elegir la capa; el HTML explica la elegida. HTML: diagrama de capas.
3. **Por qué importa y el limpiador** (8 min; antes eran dos pestañas). Archetype: Narrative. Cuatro beneficios: mantenimiento, coherencia, accesibilidad y velocidad, cada uno con una pregunta y una respuesta corta. HTML: cuatro tarjetas.
   Debajo de los beneficios, el limpiador: cómo actúa, paso a paso: leer el tema, recorrer cada visual, quitar el formato manual que el tema ya cubre, respetar lo que no debe tocar (fx, cuadros de texto, series si no se pide), informar. Segmentación de pasos; el HTML muestra un «antes → después» de propiedades. Se cierra con los modos: ensayo, copia, escritura y las opciones de exclusión.
4. **Cómo se creó el mío** (7 min). Archetype: Narrative. Un YAML (tres colores y una tipografía) produce tema, Excel, medidas y documentación. Niveles de tokens: semilla, derivado, semántico. HTML: flujo «un color → varios artefactos».
5. **Qué tuve en cuenta** (5 min). Archetype: Narrative. Las decisiones difíciles, una por tarjeta: contraste AA validado, color semántico, las dos rutas (Excel y tema), presets propios y sus límites (degradados, cuadros de texto). Segmentación de decisión; el HTML despliega la elegida.
6. **Demo en vivo** (10 min). Archetype: Narrative. Los cinco pasos de la demo como guion visible y la paleta de la marca (fija). La demo real se hace en los otros reportes.
7. **Qué llevarse** (4 min). Archetype: Narrative. Checklist de cinco acciones para empezar. Sin enlace al repositorio.

## Model requirements
- Tablas incrustadas (datos estáticos, sin gateway): `Capas`, `Limpiador`, `Decisiones` y `Pasos` (orden, título, texto y campos de apoyo), una por selector; el contenido se edita en `scripts/presentation_content.py`. El checklist y el resto van directamente en las medidas HTML
- Tabla de medidas `Presentacion` con las medidas HTML (una por bloque). Los colores se leen de `design-system/out/acme` al generar el modelo, nunca se escriben a mano
- Relaciones: las tablas de guion son independientes; la segmentación filtra su propia tabla
- Pruebas: añadir a `tests/model-checks.dax` que cada medida HTML devuelve texto no vacío y que no contiene la cadena «AXA»

## Interactividad y límites
- Interacción solo con elementos **nativos** (segmentaciones en mosaico y navegador de páginas). El visual HTML no ejecuta scripts
- Las animaciones serían CSS puro dentro del HTML. **No verificado** que el visual conserve `<style>` y `@keyframes`; se comprueba con el primer bloque antes de generar el resto. Si no funcionan, la presentación sigue siendo estática y legible
- Textos largos: cuidar el límite de longitud de una medida DAX (se divide en medidas más pequeñas si hace falta)
- Cada visual HTML lleva texto alternativo con su contenido en una frase

## Canonical design contract (resumen)
- Canvas FHD 1920x1080, margen 32, separación 24, cuadrícula 12x12; título, navegador de nueve páginas arriba y contenido debajo
- Tema: el de Acme (`acme_DVF.json`), sin cambios; sin formato manual salvo los enlaces fx y el estilo mínimo de los cuadros de texto
- Accesibilidad: contraste AA, texto alternativo en cada visual, sin información solo por color

## Implementation notes
- Generadores: `scripts/build_presentation_model.py` (modelo) y `scripts/build_presentation.py` (reporte)
- Validación: `powerbi-report-author validate`, capturas del servicio una a una (el modo `--all-pages` produce fundidos), y revisión del usuario en Desktop
- Risks:
  - Sin GUID del visual HTML no se puede construir ninguna pestaña con HTML
  - El visual HTML podría estar restringido en el tenant o requerir licencia por volumen de datos (se usan pocas filas)
