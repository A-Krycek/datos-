# SECCIÓN 3: CÓMO EJECUTAR LA BASE DE DATOS SQL SERVER Y PRUEBAS ACID

Esta guía detalla paso a paso cómo recrear y demostrar los entregables académicos de **Sistemas de Gestión de Bases de Datos** (Fases 2 y 3 - Grupo 8) en Microsoft SQL Server, y su relación con la base usada por el backend.

---

## Parte 3.1 — Aclaración de Alcance (Modelo Académico vs. MVP FastAPI)
Antes de ejecutar, revisa [`MATRIZ_CORRESPONDENCIA_DATOS.md`](../memoria_tecnica/MATRIZ_CORRESPONDENCIA_DATOS.md):
* **Modelo Académico SQL Server (Fase 3):** Contiene **51 tablas**, vistas analíticas, procedimientos almacenados, función escalar, triggers de auditoría y pruebas ACID completas.
* **Cuatro servicios FastAPI.** Las [migraciones](../../produccion/microservices/shared/migrations/) definen 16 tablas en la base limpia. A las 11 entidades iniciales se suman arista_red, movimiento, detalle_movimiento, auditoria_eventos y schema_migrations. La quinta migración conserva ese total. [Consulta de verificación](../notebooklm/05_Datos_y_correcciones.md).

---

## Parte 3.2 — Orden Secuencial de Ejecución en SQL Server (SSMS)

**Atención.** El primer script ejecuta DROP DATABASE sobre BD_ECORAEE_CLOUD si existe. El último incluye un ejercicio que deja inconsistencias deliberadas. Verificar el servidor seleccionado y usar una instancia de laboratorio descartable, aislada de datos que se quieran conservar.

Abrir **Microsoft SQL Server Management Studio (SSMS)** o **Azure Data Studio**, conectarse a la instancia local y ejecutar **en este orden exacto** los scripts ubicados en [`database/sql_server/fase3_grupo8/`](../../archivo_academico/database/sql_server/fase3_grupo8/):

| Orden | Script SQL | Propósito y Objetos Creados |
| :---: | :--- | :--- |
| **1** | `01_DDL.sql` | Crea la base de datos `BD_ECORAEE_CLOUD`, sus 51 tablas normalizadas, PKs, FKs, `CHECK constraints` e índices. |
| **2** | `02_DML.sql` | Inserta los catálogos iniciales, centros de acopio, usuarios por rol, dispositivos de prueba y trazabilidad inicial. |
| **3** | `03_pruebas.sql` | Prueba intencionalmente violaciones a restricciones `CHECK` y `FK` para demostrar que el motor rechaza datos inválidos. |
| **4** | `04_consultas.sql` | Ejecuta consultas analíticas del negocio con `JOIN`, subconsultas y agregaciones (Fase 2). |
| **5** | `05_vistas.sql` | Crea 3 vistas: `VW_DISPOSITIVOS_ESTADO_ACTUAL`, `VW_INVENTARIO_CENTRO_ESTADO`, `VW_DISPOSITIVOS_PENDIENTES_EVALUACION` y ejecuta sus `SELECT`. |
| **6** | `06_programables.sql` | Crea `SP_REGISTRAR_EVALUACION_TECNICA`, `SP_TRANSFERIR_DISPOSITIVO` y la función escalar `FN_DIAS_SIN_CIERRE_TRAZABILIDAD`. |
| **7** | `07_triggers.sql` | Crea los disparadores `TRG_DISPOSITIVO_GUARDAR_HISTORIAL` (auditoría automática) y `TRG_PREVENIR_CIERRE_SIN_DESTINO_FINAL` (regla `RN-08`). |
| **8** | `08_transacciones.sql` | Demuestra ACID con 3 casos: **Caso A** (`COMMIT` correcto), **Caso B** (error forzado con `ROLLBACK` íntegro) y **Caso C** (mismo error sin transacción dejando datos corruptos). |

---

## Parte 3.3 — Verificación de Correcciones Docentes (19 de Octubre)
* La entidad débil `DETALLE_MOVIMIENTO` conserva la clave parcial `numero_linea` y la clave primaria compuesta `(id_movimiento, numero_linea)` junto a restricción única `(id_movimiento, id_dispositivo)`.
* Toda terminología ajena al dominio RAEE fue depurada conforme a [`RETROALIMENTACION_DOCENTE_BDD_19_OCT.md`](../memoria_tecnica/RETROALIMENTACION_DOCENTE_BDD_19_OCT.md).
