# LAB 00 — Environment Setup

**Contexto y objetivo.** Northforge necesita un entorno de aprendizaje que se pueda reconstruir y que no interfiera con la demo. Verifica capacidad, permisos y alcance Git; fija una referencia de recuperación antes de crear ítems.

**Prerrequisitos y tiempo.** Sesión del portal ya disponible, VS Code y Git local; 45–60 min. Si el portal pide autenticación, no la automatices como parte de esta inicialización. No instalar nada ni pulsar Sync, Update, Commit, Disconnect o Apply. No hace falta probar permisos mediante escrituras.

## Actividades y validación

1. **Vigencia.** En OneLake Catalog → Govern → Capacities → Trial, comprueba expiración o días restantes de la capacidad asignada. Si no se muestra, registra «no visible con mi rol», fecha de consulta y fuente. Contrasta con el final del 3 de enero. No deduzcas la fecha a partir del SKU.
2. **Acceso.** En configuración y acceso de `ws-neto-trial`, contrasta FTL64, West Europe y Workspace Admin donde sean visibles. Separa permisos del workspace, Git, APIs y capacidad. Anota si puedes ver Monitoring Hub, Workspace Monitoring, Capacity Metrics y Deployment Pipelines; la visibilidad no prueba el permiso de ejecución. No hagas llamadas REST ni actives nada.
3. **Git.** En configuración → Integración Git, anota repositorio, rama y carpeta exacta (incluida raíz si corresponde). En control de código fuente, observa estado e ítems detectados. Contrasta con la [línea base](../docs/BASELINE.md) y distingue estado local de estado remoto. No cambies la conexión.
4. **Convención y recuperación.** Describe dónde dejarías un ítem `ACA_` sin mover la demo y qué reconstruirías si caduca el Trial. Separa definiciones, datos, conexiones y permisos. Ensaya la secuencia en papel con el [plan](../PLANS.md); no crees un workspace.

**Criterios de aceptación.** Matriz breve con fecha, hecho observado y evidencia/no visibilidad; carpeta Git inequívoca o bloqueo registrado para versionar ítems; vigencia conocida o riesgo explícito; ningún cambio en Fabric ni en la demo. Identifica la primera decisión si el Trial no cubre el calendario. Revisión antes de marcar completado.

**Evidencia.** Notas o capturas saneadas: vigencia, carpeta Git y estado, rol/funciones y resumen de recuperación. No copies correos, tokens, IDs innecesarios ni datos de otros espacios.

**Pistas progresivas.** (1) La vigencia pertenece a la capacidad, no a la rama ni al workspace. (2) El tipo de licencia del workspace no indica cuándo comenzó el Trial. (3) Git puede guardar definiciones sin los datos de OneLake; reconstruye estos mediante semilla, carga y validación.

**Alternativas y seguridad.** Si un detalle no es visible, documenta quién puede confirmarlo, sin elevar permisos. Si vence pronto, adelanta labs de capacidad activa y desplaza la documentación; no planifiques cargas ni cambios de capacidad en este lab. No hay limpieza en Fabric porque no se crea nada.

**Referencias oficiales, consultadas el 18/12/2026:** [Trial](https://learn.microsoft.com/en-us/fabric/get-started/fabric-trial), [roles de workspace](https://learn.microsoft.com/en-us/fabric/fundamentals/roles-workspaces), [integración Git](https://learn.microsoft.com/en-us/fabric/cicd/git-integration/git-get-started). Capacidades, roles e integración Git documentados; visibilidad y permisos efectivos dependen del entorno. Sin comandos/API nuevos que validar.
