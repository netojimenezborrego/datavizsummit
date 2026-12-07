# Report Spec

> Estado: **pendiente de aprobación**. No se ha creado ningún archivo de modelo ni de reporte.

## Report identity
- Report name: Acme Seguros - Siniestros (versión bien organizada)
- Semantic model: AcmeSeguros (nuevo; se crea tras la aprobación)
- Audience: asistentes a la charla (analistas de Power BI y responsables de negocio) viendo una demo de mantenibilidad
- Primary purpose: mostrar cómo un reporte con imagen corporativa, bien organizado y sin formato manual se mantiene cambiando un solo YAML
- Delivery target: PBIP local en `datavizsummit/bueno/`, commit a `main` y sincronización con `ws-neto-trial` mediante integración Git (la hace el usuario con *Update*)

## Semantic model binding
- Entry mode:          No Model -> se crea primero con `semantic-model-authoring` (flujo create-model) y después se enlaza como Local Model
- Workspace name:      ws-neto-trial (solo para la sincronización por Git)
- Workspace ID:        6a214ec1-6251-49ca-b372-202f54fa0979
- Model name:          AcmeSeguros
- Model ID:            se asigna al sincronizar
- connectionString:    byPath `../AcmeSeguros.SemanticModel`

## User decisions and constraints
- Scope: primera construcción enfocada; 3 páginas (resumen, detalle analítico, documentación del mantenimiento)
- Page count: 3
- Interactivity: navegador de páginas; 3 segmentaciones en línea en la página 1 y barra lateral de filtros en la página 2; sin drillthrough ni marcadores
- Design direction: el tema es el del Design System (`design-system/out/acme/Main_Theme.json`); no se inventa paleta
- Publishing: solo mediante commit a `main` y sincronización Git por el usuario; no se usan las APIs de publicación
- Tooling: ver "Estado de dependencias"
- Model edit permissions: el modelo es nuevo; se crea desde cero con datos sintéticos
- Accessibility: contraste WCAG AA, texto alternativo en todos los gráficos, sin rojo sobre rojo
- Data caveats: datos 100 % sintéticos (semilla fija); el estado "Abierto" no tiene días de cierre

## Estado de dependencias

| Dependencia | Estado |
|---|---|
| Semantic model | No existe; se crea tras la aprobación |
| PBIP/PBIR | Se genera en `datavizsummit/bueno/` |
| Power BI Desktop | No disponible en este entorno (Linux). Vista previa y capturas: **manuales por el usuario** |
| powerbi-modeling-mcp | Disponible el local (modo offline sobre TMDL). Los servidores en la nube no se conectan |
| Report-authoring CLI (`powerbi-report-author`) | No instalado; el método de instalación se lee del modo `authoring` tras la aprobación |
| Fabric publishing | `az` autenticado en el trial; la publicación es por Git |
| Node generator | Node 22 disponible |

## Narrative
- Core story: un reporte de siniestros claro y con marca propia cuyo color, tipografía y formato salen de un único origen
- Audience promise: en 10 segundos se ve cuánto se reclama, cuánto se paga y dónde se concentran los rechazos
- Key questions answered:
  - ¿Cuántos siniestros hay, cuánto se paga y cuánto tarda en cerrarse?
  - ¿Qué producto, región o canal concentra los rechazos?
  - ¿Cómo se mantiene este reporte cuando cambia la marca?

## Design identity
- Tone: corporativo claro, sobrio y accesible (superficie blanca, azul marino de marca, acento azul, resaltado naranja de uso escaso)
- Signature: banda de título con el insight, tarjetas KPI con contexto derivado y color semántico fijo por medida en todo el reporte
- Brownfield delta: no aplica (greenfield)

## Page plan
1. Siniestros 2024-2025: ¿cuánto se paga y cuánto tarda en cerrarse?
   - Archetype: Executive Summary
   - Layout variant (A/B/C): A; el volumen total y su evolución mensual dominan la lectura ejecutiva
   - Purpose: dar el pulso general
   - Visuals: 4 tarjetas KPI con contexto, línea mensual, barras por línea de producto, tabla por producto
   - Fields/measures: Siniestros, % Pagado, Importe pagado, Días medios de cierre
   - Slicers/interactions: Año, Línea de producto y Región en línea (arriba a la derecha)
2. ¿Dónde se concentran los rechazos? Producto, región y canal
   - Archetype: Analytical Canvas
   - Layout variant (A/B/C): A (barra lateral de filtros); el análisis cruza cuatro dimensiones
   - Purpose: encontrar el origen de los rechazos y de los cierres lentos
   - Visuals: matriz Región x Línea de producto con formato condicional, barras por canal, columnas por línea de producto, tabla de detalle
   - Fields/measures: % Rechazado, % Pagado, Días medios de cierre, Importe reclamado, Importe pagado
   - Slicers/interactions: Año, Línea de producto, Región y Canal en la barra lateral
3. Cómo se mantiene este reporte: un color, una sola fuente
   - Archetype: Narrative Story
   - Layout variant (A/B/C): A; tres columnas de explicación y una tabla viva de tokens
   - Purpose: documentar el flujo de mantenimiento dentro del propio reporte
   - Visuals: tres cuadros de texto y una tabla con los tokens leídos del Lakehouse
   - Fields/measures: Tokens[category], Tokens[token_id], Tokens[value], Tokens[tier]
   - Slicers/interactions: ninguno

## Design system summary
- Theme name + base palette: `Acme Seguros DVF`, base `Fluent2-CY26SU08`; primario `#1F3A5F`, acento `#2E86AB`, resaltado `#F18F01`
- Color semantics: Siniestros = azul marino; % Pagado = verde azulado (positivo); % Rechazado = rojo apagado (negativo); Importe pagado = azul acento; Días medios de cierre = ocre. Un color por medida en todas las páginas
- Typography pairing: Segoe UI para todo; escala del tema (callout 22, header 13, title 12, label 11)
- Layout pattern: FHD 1920 x 1080, márgenes 32, separación 24, cuadrícula 12 x 12
- Accessibility commitments: contraste AA validado por el generador del Design System; texto alternativo en cada gráfico; sin información solo por color

**Dos rutas de color (la clave de la demo):**
- *Ruta Excel (fx):* las tarjetas KPI y las series principales de la línea y de las barras de la página 1 enlazan su color a medidas `_Color ...` de la tabla `Tokens`. Cambian al actualizar el modelo
- *Ruta tema:* todo lo demás (textos, ejes, tabla, matriz, valores por defecto). Cambia al aplicar el tema y sincronizar

## Model requirements
- Existing measures: ninguna (modelo nuevo)
- Tablas: `FactClaim` (50.000 filas), `DimDate`, `DimProduct`, `DimRegion`, `DimChannel`, `Tokens` (hoja `Tokens_Import` de `Tokens.xlsx` en el Lakehouse `lh_acme_tokens`, 161 filas, columnas `token_id`, `category`, `value`, `tier`) y `Medidas` (tabla solo de medidas)
- Origen de datos: las cinco tablas del dataset van **incrustadas y comprimidas** en consultas de Power Query (sin gateway ni credenciales); `Tokens` se lee del Lakehouse
- New measures (carpetas de visualización entre paréntesis):
  - Siniestros, Siniestros pagados, Siniestros rechazados, Siniestros abiertos (Volumen)
  - Importe reclamado, Importe pagado, % Cobertura = pagado / reclamado (Importes)
  - % Pagado, % Rechazado, % Abierto (Ratios; cociente de totales)
  - Días medios de cierre, Días medios de cierre (pagados) (Tiempos; promedio solo de siniestros cerrados)
  - Las 116 medidas `_Color ...` ocultas de `design-system/out/acme/tokens_measures.tmdl`, en la tabla `Tokens`
- New calculated columns: `DimDate[MonthStart]` (primer día del mes, para el eje de la línea) y orden de `DimDate[Month]` por `MonthNumber`
- Relationship/sort requirements: `FactClaim` a cada dimensión, varios a uno, filtro unidireccional; `DimDate` marcada como tabla de fechas; columnas clave ocultas
- Supuestos de negocio (a confirmar): "pagado" = estado `Pagado`; los ratios se calculan sobre número de siniestros, no sobre importe

## Canonical design contract

```yaml
Design Brief:
  generated_by: powerbi-report-cli
  contract_version: 1
  mode: greenfield
  design_identity:
    tone: "Corporativo claro y accesible: superficie blanca, azul marino de marca, acento azul, resaltado naranja escaso; densidad media"
    signature: "Banda de título con el insight, tarjetas KPI con contexto derivado y color semántico fijo por medida en todas las páginas"
  archetype: Executive Summary
  navigation_model: page_navigator
  color_map:
    - measure: Medidas[Siniestros]
      color: "#1F3A5F"
      tint: "#DDE1E7"
    - measure: Medidas[% Pagado]
      color: "#308C9A"
      tint: "#E0EEF0"
    - measure: Medidas[% Rechazado]
      color: "#B34E4E"
      tint: "#F4E4E4"
    - measure: Medidas[Importe pagado]
      color: "#2E86AB"
      tint: "#E0EDF2"
    - measure: Medidas[Días medios de cierre]
      color: "#D78001"
      tint: "#F9ECD9"
  pages:
    - name: "Siniestros 2024-2025: ¿cuánto se paga y cuánto tarda en cerrarse?"
      role: landing
      archetype: Executive
      layout_variant: A
      variant_rationale: "El volumen total y su evolución mensual son la señal principal, por eso la línea y las barras se reparten el centro de la página."
      navigation:
        - element: page_navigator
          action: PageNavigation
          target: "Resumen, Detalle de rechazos, Mantenimiento"
          label: "Resumen | Detalle de rechazos | Mantenimiento"
      page_background: "#FFFFFF"
      layout_summary: "Banda superior con título, navegador y tres segmentaciones; fila de cuatro tarjetas KPI; línea mensual y barras por línea de producto; tabla por producto abajo."
      layout_contract:
        canvas:
          width: 1920
          height: 1080
          margin: 32
          gutter: 24
          snap: 8
        grid:
          columns: 12
          rows: 12
          regions:
            header:  [1, 1, 6, 2]
            nav:     [6, 1, 9, 2]
            filters: [9, 1, 13, 2]
            kpis:    [1, 2, 13, 4]
            trend:   [1, 4, 7, 9]
            hero:    [7, 4, 13, 9]
            detail:  [1, 9, 13, 13]
        placements:
          - id: page_title
            region: header
            kind: textbox
            text: "Siniestros 2024-2025: ¿cuánto se paga y cuánto tarda en cerrarse?"
            purpose: "Plantear la pregunta de la página antes de cualquier gráfico."
          - id: page_nav
            region: nav
            kind: pageNavigator
            purpose: "Moverse entre las tres páginas con etiquetas que anticipan el destino."
          - id: year_slicer
            region: filters
            kind: slicer
            field_bindings: DimDate[Year]
            slicer_type: dropdown
            slot: 1
            of: 3
          - id: line_slicer
            region: filters
            kind: slicer
            field_bindings: DimProduct[ProductLine]
            slicer_type: dropdown
            slot: 2
            of: 3
          - id: region_slicer
            region: filters
            kind: slicer
            field_bindings: DimRegion[Region]
            slicer_type: dropdown
            slot: 3
            of: 3
          - id: kpi_claims
            region: kpis
            kind: cardVisual
            purpose: "¿Cuántos siniestros hay y cuántos siguen abiertos?"
            field_bindings: Medidas[Siniestros]
            color_strategy: measure_match
            insight_basis: "Etiqueta de referencia con Medidas[Siniestros abiertos]: cuántos siguen sin cerrar."
            slot: 1
            of: 4
          - id: kpi_paid_rate
            region: kpis
            kind: cardVisual
            purpose: "¿Qué parte de los siniestros termina pagándose?"
            field_bindings: Medidas[% Pagado]
            color_strategy: semantic
            insight_basis: "Etiqueta de referencia con Medidas[% Rechazado]: la parte que se rechaza."
            slot: 2
            of: 4
          - id: kpi_paid_amount
            region: kpis
            kind: cardVisual
            purpose: "¿Cuánto dinero se ha pagado y qué parte de lo reclamado cubre?"
            field_bindings: Medidas[Importe pagado]
            color_strategy: measure_match
            insight_basis: "Etiqueta de referencia con Medidas[% Cobertura]: pagado sobre reclamado."
            slot: 3
            of: 4
          - id: kpi_days
            region: kpis
            kind: cardVisual
            purpose: "¿Cuántos días tarda de media en cerrarse un siniestro?"
            field_bindings: Medidas[Días medios de cierre]
            color_strategy: measure_match
            insight_basis: "Etiqueta de referencia con Medidas[Días medios de cierre (pagados)]: el tiempo de los que sí se pagan."
            slot: 4
            of: 4
          - id: claims_trend
            region: trend
            kind: lineChart
            purpose: "¿Cómo evoluciona el volumen de siniestros mes a mes?"
            field_bindings: { Category: "DimDate[MonthStart]", Y: "Medidas[Siniestros]" }
            color_strategy: measure_match
          - id: claims_by_line
            region: hero
            kind: barChart
            purpose: "¿Qué líneas de producto concentran más siniestros?"
            field_bindings: { Category: "DimProduct[ProductLine]", Y: "Medidas[Siniestros]" }
            sort_policy: value_desc
            color_strategy: measure_match
          - id: product_detail
            region: detail
            kind: tableEx
            purpose: "¿Qué productos tienen más importe reclamado y peor cierre?"
            field_bindings: ["DimProduct[ProductName]", "Medidas[Siniestros]", "Medidas[Importe reclamado]", "Medidas[Importe pagado]", "Medidas[% Pagado]", "Medidas[Días medios de cierre]"]
            sort_policy: value_desc
        space_audit:
          content_cell_count: 132
          placed_cell_count: 132
          empty_cell_pct: 0
          unplaced_regions: []
          largest_region:
            name: detail
            pct_of_content: 36
          balance_rationale: "Tarjetas KPI en dos filas de cuadrícula, dos paneles de análisis equilibrados de 30 celdas cada uno y una tabla de detalle de cuatro filas; sin bandas vacías."
    - name: "¿Dónde se concentran los rechazos? Producto, región y canal"
      role: detail
      archetype: Analytical
      layout_variant: A
      variant_rationale: "El análisis cruza producto, región, canal y año, así que una barra lateral de filtros sostiene cuatro segmentaciones sin tapar los gráficos."
      navigation:
        - element: page_navigator
          action: PageNavigation
          target: "Resumen, Detalle de rechazos, Mantenimiento"
          label: "Resumen | Detalle de rechazos | Mantenimiento"
      page_background: "#FFFFFF"
      layout_summary: "Título y navegador arriba; barra lateral izquierda con cuatro segmentaciones; matriz de calor como pieza principal; dos gráficos de apoyo; tabla de detalle."
      layout_contract:
        canvas:
          width: 1920
          height: 1080
          margin: 32
          gutter: 24
          snap: 8
        grid:
          columns: 12
          rows: 12
          regions:
            header: [1, 1, 9, 2]
            nav:    [9, 1, 13, 2]
            rail:   [1, 2, 4, 13]
            hero:   [4, 2, 13, 6]
            charts: [4, 6, 13, 9]
            detail: [4, 9, 13, 13]
        placements:
          - id: page_title
            region: header
            kind: textbox
            text: "¿Dónde se concentran los rechazos? Producto, región y canal"
            purpose: "Plantear la pregunta de la página antes de cualquier gráfico."
          - id: page_nav
            region: nav
            kind: pageNavigator
            purpose: "Moverse entre las tres páginas con etiquetas que anticipan el destino."
          - id: year_slicer
            region: rail
            kind: slicer
            field_bindings: DimDate[Year]
            slicer_type: list
            slot: 1
            of: 4
          - id: line_slicer
            region: rail
            kind: slicer
            field_bindings: DimProduct[ProductLine]
            slicer_type: list
            slot: 2
            of: 4
          - id: region_slicer
            region: rail
            kind: slicer
            field_bindings: DimRegion[Region]
            slicer_type: list
            slot: 3
            of: 4
          - id: channel_slicer
            region: rail
            kind: slicer
            field_bindings: DimChannel[Channel]
            slicer_type: list
            slot: 4
            of: 4
          - id: rejection_heatmap
            region: hero
            kind: pivotTable
            purpose: "¿Qué combinaciones de región y línea de producto rechazan más?"
            field_bindings: { Rows: "DimRegion[Region]", Columns: "DimProduct[ProductLine]", Values: "Medidas[% Rechazado]" }
            sort_policy: category_asc
            color_strategy: gradient
          - id: paid_by_channel
            region: charts
            kind: barChart
            purpose: "¿Qué canal consigue más siniestros pagados?"
            field_bindings: { Category: "DimChannel[Channel]", Y: "Medidas[% Pagado]" }
            sort_policy: value_desc
            color_strategy: measure_match
            slot: 1
            of: 2
          - id: days_by_line
            region: charts
            kind: columnChart
            purpose: "¿Qué línea de producto tarda más en cerrar?"
            field_bindings: { Category: "DimProduct[ProductLine]", Y: "Medidas[Días medios de cierre]" }
            sort_policy: value_desc
            color_strategy: measure_match
            slot: 2
            of: 2
          - id: product_table
            region: detail
            kind: tableEx
            purpose: "¿Qué productos acumulan más importe reclamado y más rechazos?"
            field_bindings: ["DimProduct[ProductName]", "Medidas[Siniestros]", "Medidas[Importe reclamado]", "Medidas[Importe pagado]", "Medidas[% Rechazado]"]
            sort_policy: value_desc
        space_audit:
          content_cell_count: 99
          placed_cell_count: 99
          empty_cell_pct: 0
          unplaced_regions: []
          largest_region:
            name: hero
            pct_of_content: 36
          balance_rationale: "La matriz de calor y la tabla de detalle ocupan 36 celdas cada una, los dos gráficos de apoyo comparten 27; la barra lateral se excluye como filtro justificado por tener cuatro segmentaciones."
    - name: "Cómo se mantiene este reporte: un color, una sola fuente"
      role: detail
      archetype: Narrative
      layout_variant: A
      variant_rationale: "La página explica un flujo en tres pasos, por eso tres columnas de texto sobre una tabla viva con los tokens leídos del Excel."
      navigation:
        - element: page_navigator
          action: PageNavigation
          target: "Resumen, Detalle de rechazos, Mantenimiento"
          label: "Resumen | Detalle de rechazos | Mantenimiento"
      page_background: "#FFFFFF"
      layout_summary: "Título y navegador arriba; tres columnas de texto explicativas; tabla de tokens a todo lo ancho."
      layout_contract:
        canvas:
          width: 1920
          height: 1080
          margin: 32
          gutter: 24
          snap: 8
        grid:
          columns: 12
          rows: 12
          regions:
            header:        [1, 1, 9, 2]
            nav:           [9, 1, 13, 2]
            col_source:    [1, 2, 5, 8]
            col_routes:    [5, 2, 9, 8]
            col_checklist: [9, 2, 13, 8]
            token_table:   [1, 8, 13, 13]
        placements:
          - id: page_title
            region: header
            kind: textbox
            text: "Cómo se mantiene este reporte: un color, una sola fuente"
            purpose: "Plantear la idea central de la página antes del detalle."
          - id: page_nav
            region: nav
            kind: pageNavigator
            purpose: "Moverse entre las tres páginas con etiquetas que anticipan el destino."
          - id: text_source
            region: col_source
            kind: textbox
            text: "Una fuente de verdad. El color vive en el archivo del cliente (tres colores de marca y una tipografía). El build genera el tema, el Excel de tokens, las medidas y la documentación."
            purpose: "Explicar dónde se decide el color."
          - id: text_routes
            region: col_routes
            kind: textbox
            text: "Dos vías. El Excel del Lakehouse cambia lo enlazado por fx al actualizar el modelo. El tema cambia todo lo demás al aplicarlo y sincronizar."
            purpose: "Explicar qué cambia con cada vía y cuándo."
          - id: text_checklist
            region: col_checklist
            kind: textbox
            text: "Antes de publicar. Validación en PASSED, Excel y tema actualizados a la vez, reporte revisado página por página en Power BI Desktop."
            purpose: "Dar la lista corta de comprobaciones."
          - id: token_table
            region: token_table
            kind: tableEx
            purpose: "¿Qué tokens de color lee ahora mismo este reporte desde el Lakehouse?"
            field_bindings: ["Tokens[category]", "Tokens[token_id]", "Tokens[value]", "Tokens[tier]"]
            sort_policy: category_asc
        space_audit:
          content_cell_count: 132
          placed_cell_count: 132
          empty_cell_pct: 0
          unplaced_regions: []
          largest_region:
            name: token_table
            pct_of_content: 45
          balance_rationale: "Tres columnas de texto iguales de 24 celdas explican el flujo y la tabla de tokens lo demuestra con datos vivos; la página tiene un solo visual de datos, así que ninguna región de datos desplaza a otros."
  interaction_pattern:
    drill_targets: []
    cross_filter_rules: "Filter entre visuales de la misma página; las segmentaciones de cada página son independientes."
  accessibility:
    alt_text_strategy: "chart+structure: tipo de gráfico, medida, dimensión y la lectura principal en una frase."
    contrast_notes: "El color de texto y de superficie lo valida el generador del Design System (RESULT: PASSED). Tintes por debajo de 3:1 solo en rellenos, nunca en texto ni líneas."
  theme:
    base: "existing theme preserved: design-system/out/acme/Main_Theme.json (Acme Seguros DVF, base Fluent2-CY26SU08)"
    user_overrides: "No cambiar ningún color del Design System; no aplicar formato manual en los visuales, salvo los enlaces fx a medidas _Color. Asignar presets DVF en tablas, matriz, tarjetas y navegador."
```

## Implementation notes

- Model changes: crear `AcmeSeguros` en formato TMDL (modo offline con el MCP local de modelado), con datos incrustados, relaciones, tabla de fechas, tabla `Medidas` con carpetas, tabla `Tokens` desde el Lakehouse y las medidas `_Color ...`
- PBIR/report authoring: generar el reporte con el modo `authoring`; instalar antes el CLI de autoría (método a leer en ese modo)
- Validation: JSON válido, `definition.pbir` apuntando al modelo, 3 páginas y el número esperado de visuales, medidas sin errores
- Desktop screenshot verification: **no se puede hacer aquí**; la revisión visual en Power BI Desktop la hace el usuario
- Publishing boundary: commit a `main` de `netojimenezborrego/datavizsummit`; la sincronización con el workspace la hace el usuario
- Entregable adicional: el reporte "mal diseñado" (`datavizsummit/malo/`) se genera con un script a partir de este mismo reporte (mismas páginas, visuales y campos) con formato manual disperso, para probar el limpiador
- Risks:
  - El primer refresh de `Tokens` pide configurar la credencial del Lakehouse en el servicio (paso manual)
  - Un reporte con enlace `byPath` a un modelo en otra carpeta puede no resolverse al sincronizar por Git; se verifica al construir
  - Los datos incrustados hacen el modelo de más de 1 MB
  - Sin Desktop aquí, la apariencia solo se confirma cuando el usuario lo abra
