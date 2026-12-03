# Matriz de correspondencia de datos — EcoRAEE

Esta matriz separa el modelo académico completo de la superficie MVP implementada por la API. El DDL de Fase 3 contiene 51 tablas; el backend local implementa 10 tablas operativas y la tabla `evidencia` añadida para cerrar la trazabilidad S3.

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
| `historial_estado` | Trazabilidad | Secuencia inmutable de eventos |
| `evaluacion_tecnica` | `/devices/evaluations` | Dictamen técnico |
| `destino_final` | `/devices/final-destination` | Cierre de trazabilidad |
| `evidencia` | `/evidences` | Metadatos S3, hash y auditoría de carga |

## Modelo académico de Fase 3

Las restantes tablas del DDL —personas, especializaciones de dispositivo, movimientos, detalle de movimiento, inventario, órdenes, tratamientos, componentes, red, auditoría, alertas e indicadores— permanecen como entregable académico y no deben presentarse como endpoints MVP implementados hasta que exista migración, router y prueba de integración correspondiente.

## Compatibilidad con la corrección docente

- `DETALLE_MOVIMIENTO` conserva la clave parcial `numero_linea` y la PK `(id_movimiento, numero_linea)`.
- Se conserva la restricción única `(id_movimiento, id_dispositivo)`.
- El modelo conceptual Chen permanece sin tipos físicos ni claves foráneas.
- La tabla `EVIDENCIA` del DDL académico es la fuente de referencia para extender el MVP; `evidencia` es su representación reducida local y debe migrarse con una correspondencia explícita antes de conectar el modelo completo.
