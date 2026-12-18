# Temario y matriz preliminar de viabilidad

Estimación para el entorno declarado; `FULLY_SUPPORTED` significa que no se identifica una dependencia adicional para el recorrido base, no disponibilidad probada. Las demás etiquetas indican la condición dominante, no el estado de progreso. Dependencias indican orden recomendado; un recorrido parcial puede usar evidencias sintéticas cuando una rama no esté disponible. Confirmar GA/Preview y permisos antes de cada ficha.

| LAB | Tema | Viabilidad | Dep. | Validación o alternativa |
|---|---|---|---|---|
| [00](../labs/LAB-00.md) | Environment Setup | FULLY_SUPPORTED | — | Comprobaciones de solo lectura y procedimiento de recuperación. |
| [01](../labs/LAB-01.md) | OneLake, Lakehouse y Warehouse | FULLY_SUPPORTED | 00 | Capacidad activa y creación manual de ítems. |
| 02 | Data Pipelines parametrizados | FULLY_SUPPORTED | 01 | Validar parámetros y destinos sintéticos. |
| 03 | Copy Job y cargas incrementales | PARTIALLY_SUPPORTED | 01 | Verificar conector, modo incremental y reintentos. |
| 04 | Dataflows Gen2 y Fast Copy | PARTIALLY_SUPPORTED | 01 | Validar elegibilidad de origen y transformaciones. |
| 05 | Notebooks, Spark Environments y librerías | FULLY_SUPPORTED | 01 | Verificar runtime y librerías permitidas. |
| 06 | Shortcuts internos y externos | REQUIRES_EXTERNAL_RESOURCE | 01 | Interno primero; externo necesita origen autorizado. |
| 07 | Mirroring y Open Mirroring | REQUIRES_EXTERNAL_RESOURCE | 01 | Validar origen compatible y productor para Open Mirroring. |
| 08 | Orquestación de procesos y dependencias | FULLY_SUPPORTED | 02,03,05 | Inyectar fallo acotado y observar dependencias. |
| 09 | Arquitectura Medallion | FULLY_SUPPORTED | 01,05 | Definir contratos Bronze/Silver/Gold. |
| 10 | Delta Lake: MERGE, OPTIMIZE y VACUUM | PARTIALLY_SUPPORTED | 09 | VACUUM real fuera de alcance sin autorización; no reducir retención. |
| 11 | Schema Evolution y Time Travel | FULLY_SUPPORTED | 10 | Conservar historial; probar antes de cualquier limpieza. |
| 12 | Optimización Spark y V-Order | FULLY_SUPPORTED | 10 | Comparar perfiles con carga moderada. |
| 13 | Framework de procesamiento basado en metadatos | FULLY_SUPPORTED | 08,09,11 | Procesamiento dinámico, SCD1/SCD2 y watermarks. |
| 14 | Motor de calidad basado en DAMA | FULLY_SUPPORTED | 13 | Medir reglas, cuarentena y errores de integridad. |
| 15 | Warehouse y procesamiento T-SQL | FULLY_SUPPORTED | 09 | Validar procesamiento y límites frente al SQL endpoint. |
| 16 | Idempotencia y recuperación ante fallos | FULLY_SUPPORTED | 13,14,15 | Reintentos, deduplicación y registros tardíos. |
| 17 | Direct Lake on SQL endpoints | FULLY_SUPPORTED | 09,15 | Fijar dataset y consultas comparables. |
| 18 | Direct Lake on OneLake | PARTIALLY_SUPPORTED | 17 | Validar disponibilidad y equivalencia de casos. |
| 19 | Framing, caché y carga de columnas | PARTIALLY_SUPPORTED | 17,18 | Medir frío/caliente; documentar controles y límites observables. |
| 20 | DirectQuery fallback y guardrails | PARTIALLY_SUPPORTED | 17,18,19 | Contrastar los modos; no inducir saturación. |
| 21 | Seguridad en ambos modos Direct Lake | REQUIRES_ADDITIONAL_PERMISSIONS | 17,18 | Requiere identidad de prueba con permisos distintos de Admin. |
| 22 | Eventstream y Real-Time Hub | PARTIALLY_SUPPORTED | 01 | Fuente sintética acotada; verificar conector disponible. |
| 23 | Eventhouse, KQL Database y KQL | FULLY_SUPPORTED | 22 | Correlacionar mediciones y activos. |
| 24 | Real-Time Dashboards y Activator | PARTIALLY_SUPPORTED | 23 | Verificar Activator; no enviar notificaciones externas sin permiso. |
| 25 | Variable Libraries | PARTIALLY_SUPPORTED | 16 | Validar consumidores compatibles, sin secretos. |
| 26 | Deployment Pipelines avanzados | REQUIRES_ADDITIONAL_WORKSPACE | 16 | DEV→TEST real solo con segundo workspace elegible; ensayo en Git si no. |
| 27 | Deployment Plans y YAML | REQUIRES_TENANT_FEATURE | 25,26 | Preview documentada; confirmar rollout, formato y superficie YAML antes de usarla. |
| 28 | Automatización mediante Fabric REST APIs | REQUIRES_ADDITIONAL_PERMISSIONS | 00 | Validar identidad, permisos y GET acotado autorizado. |
| 29 | Fabric CLI y fabric-cicd | BLOCKED | 25,28 | Sin instalación/autenticación autorizada; revisión estática mientras tanto. |
| 30 | Monitoring Hub | FULLY_SUPPORTED | 08 | Correlacionar ejecuciones propias y errores. |
| 31 | Workspace Monitoring y Observability | REQUIRES_TENANT_FEATURE | 30 | Comprobar disponibilidad; no habilitar sin permiso. |
| 32 | Capacity Metrics y consumo de CU | REQUIRES_ADDITIONAL_PERMISSIONS | 30 | Requiere acceso a métricas de la capacidad. |
| 33 | Throttling, concurrencia y Surge Protection | PARTIALLY_SUPPORTED | 32 | Analizar trazas existentes o sintéticas; no saturar ni cambiar capacidad. |
| 34 | Alertas y registro centralizado de errores | PARTIALLY_SUPPORTED | 14,30 | Usar fallos sintéticos; comprobar canales permitidos. |
| 35 | OneLake Security | REQUIRES_ADDITIONAL_PERMISSIONS | 09,21 | Verificar disponibilidad y acceso efectivo con identidad de prueba. |
| 36 | Workspace Identity | REQUIRES_ADDITIONAL_PERMISSIONS | 28 | Validar permisos en el recurso destino e identidad aplicable. |
| 37 | OneLake Catalog, dominios y linaje | PARTIALLY_SUPPORTED | 09 | Catálogo y linaje propio; administración del dominio por separado. |
| 38 | Extracción de metadatos mediante APIs | REQUIRES_ADDITIONAL_PERMISSIONS | 28 | Solo metadatos del workspace autorizado. |
| 39 | Clasificación y protección de información | REQUIRES_TENANT_FEATURE | 37 | Validar etiquetas publicadas y permisos de uso. |
| 40 | Inventario automatizado de workspaces y artefactos | REQUIRES_ADDITIONAL_PERMISSIONS | 38 | Limitar a workspace autorizado; no usar inventario del tenant. |
| 41 | Bulk Import/Export Item Definitions | REQUIRES_ADDITIONAL_PERMISSIONS | 28,40 | Revisar cobertura por tipo; exportar primero y no importar sin autorización. |
| 42 | Workspace-as-Code | PARTIALLY_SUPPORTED | 25,29,41 | Reconstrucción real solo en destino autorizado; ensayo declarativo local. |
| 43 | Documentación automatizada | FULLY_SUPPORTED | 40 | Generar desde un inventario acotado o fixture sintético. |
| 44 | Identificación de activos sin uso | PARTIALLY_SUPPORTED | 32,40,43 | Cruzar inventario y telemetría; dato ausente no equivale a desuso. |
