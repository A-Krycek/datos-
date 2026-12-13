# Matriz de correspondencia de datos — EcoRAEE

Esta matriz separa el modelo académico completo de la superficie MVP implementada por la API. El DDL de Fase 3 declara 51 tablas. La versión modular tiene 11 entidades del MVP inicial, las tablas de rutas, movimientos y detalle, una tabla de auditoría y otra para controlar migraciones. [Consulta y recuento](../notebooklm/05_Datos_y_correcciones.md).

## Tablas MVP implementadas por la API

| Tabla | Consumida por | Alcance |
|---|---|---|
| `rol_sistema` | Seed y RBAC | Catálogo académico mínimo |
| `usuario` | `/auth` | Autenticación y roles |
| `categoria_dispositivo` | Seed/catalogación | Catálogo reducido |
| `centro_acopio` | `/devices/centers` | Capacidad y ubicación |
| `lote` | `/devices/batches` | Recepción de lotes |
| `estado_dispositivo` | Trazabilidad | Estados del ciclo de vida |
| `dispositivo` | `/devices` | Inventario principal |
| `historial_estado` | Trazabilidad | Secuencia ordenada de eventos |
| `evaluacion_tecnica` | `/devices/evaluations` | Dictamen técnico |
| `destino_final` | `/devices/final-destination` | Cierre de trazabilidad |
| `evidencia` | `/evidences` | Metadatos S3, hash y auditoría de carga |
| `auditoria_eventos` | Publicador compartido | Registra evento, QR y modo de entrega |
| `arista_red` | `/network` | Capacidades semanales por par dirigido, límite de contingencia y origen de ejemplo |
| `schema_migrations` | Ejecutor de migraciones | Versiones ya aplicadas |
| `movimiento` | `/devices/movements` | Salida y recepción con responsables, fecha y centros |
| `detalle_movimiento` | `/devices/movements` | Línea por equipo con peso de salida y referencia a foto |

## Modelo académico de Fase 3

Las restantes tablas del DDL —personas, especializaciones de dispositivo, inventario, órdenes, tratamientos, componentes, modelo ampliado de red, auditoría, alertas e indicadores— permanecen como entregable académico y no deben presentarse como endpoints MVP implementados hasta que exista migración, router y prueba de integración correspondiente.

## Compatibilidad con la corrección docente

- `DETALLE_MOVIMIENTO` conserva la clave parcial `numero_linea` y la PK `(id_movimiento, numero_linea)`.
- Se conserva la restricción única `(id_movimiento, id_dispositivo)`.
- El modelo conceptual Chen permanece sin tipos físicos ni claves foráneas.
- La tabla `EVIDENCIA` del DDL académico es la fuente de referencia para extender el MVP; `evidencia` es su representación reducida local y debe migrarse con una correspondencia explícita antes de conectar el modelo completo.
