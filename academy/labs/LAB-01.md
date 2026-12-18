# LAB 01 — OneLake, Lakehouse y Warehouse

**Contexto y reto.** Northforge recibe pedidos de plantas y debe ofrecerlos para análisis SQL. Decide qué superficie admite aterrizaje, escritura Delta, consulta SQL y transacciones T-SQL. No construyas aún el medallion completo.

**Tiempo y prerrequisitos.** 75–90 min; capacidad activa y permisos efectivos para crear y ejecutar ítems propios, verificados a partir del LAB 00. Si el alcance Git sigue pendiente, no sincronices ni versiones definiciones nativas. La implementación remota corresponde al estudiante y no forma parte de la inicialización local.

**Requerimientos y actividades.**

1. En ítems de academia autorizados, usa `ACA_LH_BRONZE` y `ACA_WH_GOLD`. Ubícalos en `Fabric_Academy` solo si es compatible. Anota los ítems y el SQL analytics endpoint que aparece asociado al Lakehouse; deja confirmada su función.
2. Con el [contrato industrial](../datasets/SCHEMA.md), elige una muestra manual de dos pedidos, IDs distintos y cantidades 2 y 3. Usa únicamente valores ficticios. Aterriza un pequeño fichero en Files; materializa esos registros como una tabla Delta gestionada en Tables con Spark, y escribe los mismos dos registros en una tabla de prueba del Warehouse con T-SQL.
3. Compara explorador OneLake/Lakehouse, Spark y SQL. Usa `COUNT(*)`, `COUNT(DISTINCT order_id)` y `SUM(quantity)` sobre ambas tablas. Registra el tiempo hasta que el endpoint vea la tabla y los límites de escritura según la documentación; no provoques errores sobre ítems ajenos.
4. Decide si exponer tablas por el endpoint basta o si un Warehouse separado aporta valor. Explica el coste de duplicar datos para este laboratorio y por qué las siguientes prácticas podrían no necesitar la segunda copia.

**Aceptación y evidencia.** Recuento 2, claves distintas 2 y cantidad 5 en las dos tablas, o discrepancia diagnosticada y pendiente de revisión; captura saneada de Files/Tables, resultados y tabla de capacidades por superficie. No dar por válida una discrepancia sin resolver. Sin cambios en la demo.

**Pistas.** (1) Compara Files frente a Tables antes de culpar a SQL. (2) La tabla Delta debe ser visible para el endpoint; comprueba metadatos y latencia de sincronización. (3) El SQL analytics endpoint consulta las tablas Delta del Lakehouse, pero no es el motor de escritura de esos datos.

**Alternativas, rendimiento y seguridad.** Para servir Delta en SQL sin transacciones, evalúa el endpoint en lugar de duplicar en Warehouse; para ingeniería Spark, usa Lakehouse. No uses un dataset de dos filas para inferir rendimiento. Registra rutas lógicas, no tokens ni cadenas de conexión.

**Recuperación.** En una nueva ejecución, reconciliar por claves para no duplicar los dos pedidos. Mantener los ítems propios para labs posteriores si se reutilizan; no borrar ni modificar ítems de la demo. Si no hay capacidad, entrega solo el razonamiento y deja la ejecución pendiente.

**Referencias oficiales consultadas el 18/12/2026:** [guía Lakehouse vs Warehouse](https://learn.microsoft.com/en-us/fabric/fundamentals/decision-guide-lakehouse-warehouse), [SQL analytics endpoint](https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-sql-analytics-endpoint). Se usan superficies base documentadas, sin depender de funciones Preview ni REST.
