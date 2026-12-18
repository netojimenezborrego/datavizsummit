# Northforge Industrial — contrato sintético inicial

Fabricante ficticio. Las plantas fabrican y expiden repuestos; ventas, compras e inventario comparten claves de producto. Las máquinas reportan telemetría por sensores. Sin generador, credenciales ni datos cargados en esta fase.

| Entidad lógica | Grano y claves | Atributos iniciales |
|---|---|---|
| Customers | `customer_id` | `name, region, segment` |
| Products | `product_id` | `sku, category, unit_cost` |
| Suppliers | `supplier_id` | `name, region` |
| Plants | `plant_id` | `name, region` |
| Orders | `order_id`; FK customer, product, plant | Un pedido de un producto: `ordered_at, quantity, status` |
| Sales | `sale_id`; FK order | Un registro de venta: `sold_at, quantity, unit_price` |
| Purchases | `purchase_id`; FK supplier, product, plant | Una línea de compra: `purchased_at, quantity, unit_cost` |
| Inventory | `plant_id, product_id, snapshot_date` | Existencias diarias: `on_hand` |
| Shipments | `shipment_id`; FK order | Un envío: `shipped_at, delivered_at, quantity` |
| Returns | `return_id`; FK sale | Una devolución: `returned_at, quantity, reason` |
| Machines | `machine_id`; FK plant | `machine_type, commissioned_on` |
| Sensors | `sensor_id`; FK machine | `metric, unit, expected_min, expected_max` |
| Sensor Events | `event_id`; FK sensor | Una lectura: `event_at, ingested_at, value, schema_version` |

Nombres de tablas/campos en inglés y `snake_case`; FK usa el nombre de la PK. IDs estables de texto, cantidades enteras, importes decimales (EUR), marcas de tiempo UTC. Para lotes: `batch_id, source_updated_at, ingested_at`; para históricos SCD2, clave de negocio más `valid_from`, `valid_to` exclusivo e `is_current`. No usar la hora actual como semilla o fecha base.

**Escalas propuestas.** Smoke: 2 pedidos manuales. Small: 2 plantas, 30 productos, 100 pedidos y 1 000 lecturas. Medium: 10 000 pedidos y 100 000 lecturas solo si una pregunta de rendimiento lo requiere. Volumen superior: justificar y aprobar primero; no usar para saturación. Semilla base propuesta `42`, reloj base UTC configurable, orden estable e IDs derivados de entidad e índice. Mantener semilla, escala, fecha y versión del generador en un manifest reproducible.

**Lotes.** B0 limpio y con relaciones válidas. B1 añade altas, cambios SCD1/SCD2 y nuevos pedidos. B2 inyecta duplicados (idénticos y versiones), nulos, FK rota, valor de sensor fuera de rango y registros tardíos que llegaron después del watermark de negocio. B3 añade columna nullable y repite un lote para verificar idempotencia. Publicar eventos a tasa acotada y simular fallo de procesamiento reanudable en un checkpoint de academia. Mantener un manifest de defectos y resultados esperados que no dependa de la ejecución bajo prueba.
