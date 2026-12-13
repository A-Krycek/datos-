# 03. SISTEMAS DE GESTIÓN DE BASES DE DATOS — DOCUMENTACIÓN DE DECISIONES, EJECUCIÓN Y DEFENSA

[Guía de correspondencia y ejercicio de integridad](../notebooklm/05_Datos_y_correcciones.md) · [Migraciones actuales](../../produccion/microservices/shared/migrations/). El DDL de fase 3 elimina la base homónima al inicio. Usar una instancia académica descartable. Las referencias al backend de Parte II corresponden al monolito.

**Asignatura:** Sistemas de Gestión de Bases de Datos (`05-SIN-A`)  
**Docente:** Ing. María del Carmen Salazar Torres, Mgtr.  
**Requisitos Asociados:** `RF-BD-01` a `RF-BD-07`, `RNF-04`, `CP-02`, `CP-03`, `CP-04`, `CP-05`, `CP-06`, `CP-14`  
**Artefactos en el Repositorio:**
* [`database/diagramas_eer/`](../../archivo_academico/database/diagramas_eer/) (`Modelo Conceptual.png`, `Modelo Lógico.png`, `modelo fisico.sql`, PDFs EER aprobados)
* [`database/sql_server/fase2/`](../../archivo_academico/database/sql_server/fase2/) (`01_DDL.sql` a `04_consultas.sql`)
* [`database/sql_server/fase3_grupo8/`](../../archivo_academico/database/sql_server/fase3_grupo8/) (`01_DDL.sql` a `08_transacciones.sql`, `Informe_Fase3_BDD_Grupo8.pdf`)
* [`docs/memoria_tecnica/RETROALIMENTACION_DOCENTE_BDD_19_OCT.md`](../memoria_tecnica/RETROALIMENTACION_DOCENTE_BDD_19_OCT.md)
* [`backend/app/database.py`](../../versiones_academicas/parte_ii/backend/app/database.py) y [`backend/app/routers/devices.py`](../../versiones_academicas/parte_ii/backend/app/routers/devices.py)

---

## 1. El POR QUÉ de Cada Decisión de Datos

### 1.1 ¿Por qué implementar la arquitectura en SQL Server (Fases 2 y 3) y además un motor dual PostgreSQL RDS / SQLite en el Backend?
* **Decisión:** Mantener los 8 scripts oficiales T-SQL en SQL Server 2019/2022 (`BD_ECORAEE_CLOUD`) para demostrar rigor académico en vistas, triggers, procedimientos almacenados, índices filtrados y transacciones ACID, mientras que la API FastAPI de producción en AWS opera con motor dual **PostgreSQL 16 (Amazon RDS)** y **SQLite nativo**.
* **Por qué:** El syllabus (Sección 8.1) avala SQL Server o PostgreSQL para RDS; SQL Server es el estándar docente en el laboratorio presencial para T-SQL (`05_vistas.sql` a `08_transacciones.sql`), mientras que **PostgreSQL `db.t3.micro` en Amazon RDS** ofrece compatibilidad gratuita 100% en **AWS Free Tier** sin licencias comerciales de SQL Server ni sobrecarga de RAM.
* **Por qué se eliminó SQLAlchemy (`backend/app/database.py`):** SQLAlchemy generaba inconsistencias entre `cursor.lastrowid` (SQLite) y secuencias `RETURNING` (PostgreSQL). Diseñar un adaptador nativo ligero (`AdaptableConnection` / `AdaptableCursor`) con SQL parametrizado eliminó la latencia de ORM, resolvió el bug de inserción en RDS (`ac8b170`) y garantizó portabilidad total.

### 1.2 ¿Por qué separar las entidades débiles `DETALLE_MOVIMIENTO` e `HISTORIAL_ESTADO` con clave parcial?
* **Por qué:** Un dispositivo transita múltiples veces por estados a lo largo del tiempo, y un movimiento logístico agrupa varios equipos. Sobrescribir una sola columna `estado` destruiría la auditoría (`RN-01`). Por ello, `HISTORIAL_ESTADO` y `DETALLE_MOVIMIENTO` dependen en existencia e identificación de sus entidades padre (`DISPOSITIVO` y `MOVIMIENTO`), usando discriminadores secuenciales (`numero_secuencia`, `numero_linea`/`id_dispositivo`) corregidos tras la retroalimentación docente del 19 de octubre.

### 1.3 ¿Por qué convertir `DELETE /api/v1/devices/{identifier}` en Baja Lógica (`activo = 0`) en lugar de `DELETE` físico?
* **Por qué (`RN-01` / `CP-04`):** Si se ejecutara un borrado físico (`DELETE FROM dispositivo`), se perdería la cadena de custodia histórica, violando la integridad referencial o dejando huérfanos reportes ambientales previos. La baja lógica marca `activo = 0`, sella el estado previo en `historial_estado`, inserta el estado terminal `8` (`RETIRADO_BAJA`) y retorna `HTTP 204 No Content` preservando el 100% de la auditoría (verificado en Pruebas 14 y 15 de `test_api_plan.py`).

### 1.4 ¿Por qué aplicar un índice único filtrado (*Filtered Index*) para identificadores opcionales como IMEI/Serie?
* **Por qué:** Muchos dispositivos (ej. monitores o teclados) no poseen IMEI. En SQL Server, un índice `UNIQUE` estándar rechaza múltiples valores `NULL` como duplicados. Un índice filtrado (`WHERE imei IS NOT NULL`) impide duplicar IMEIs reales sin bloquear equipos que legítimamente carecen de él.

---

## 2. El CÓMO se Ejecutó Todo (Paso a Paso Real)

1. **Modelado EER y Corrección Docente (Fase 1):**
   * En notación Peter Chen estricta: claves primarias subrayadas, claves alternativas `(AK)`, herencia para `PERSONA` (`PERSONA_NATURAL`, `PERSONA_JURIDICA`) y `DISPOSITIVO` (`COMPUTADORA`, `MONITOR`, `TABLET`, `TELEFONO`, `ROUTER`, `OTROS`).
   * Tras la observación de la docente del 19 de octubre (`RETROALIMENTACION_DOCENTE_BDD_19_OCT.md`), se corrigió la entidad débil `DETALLE_MOVIMIENTO` incorporando clave parcial y se eliminó terminología comercial ("clientes/facturas") por dominios de economía circular.
2. **Modelo Físico, Normalización 3FN y Poblado (Fase 2 - `01_DDL.sql` a `04_consultas.sql`):**
   * Implementación completa en `BD_ECORAEE_CLOUD` cubriendo catálogos, actores, dispositivos, inventario, movimientos, red matemática (`NODO_RED`, `ARISTA_RED`, `ESCENARIO_RED`, `RESULTADO_FLUJO`) y auditoría (`AUDITORIA`, `ALERTA`, `INDICADOR`).
   * Ejecución de pruebas unitarias de `CHECK` y `FK` (`03_pruebas.sql`) demostrando el rechazo de 5 violaciones de integridad.
3. **Programabilidad Avanzada y Transacciones ACID (Fase 3 - `05_vistas.sql` a `08_transacciones.sql`):**
   * **Vistas (`05_vistas.sql`):** `VW_DISPOSITIVOS_ESTADO_ACTUAL`, `VW_INVENTARIO_CENTRO_ESTADO` y `VW_DISPOSITIVOS_PENDIENTES_EVALUACION`.
   * **Procedimientos y Función (`06_programables.sql`):** `SP_REGISTRAR_EVALUACION_TECNICA`, `SP_TRANSFERIR_DISPOSITIVO` (con `BEGIN TRAN / COMMIT / ROLLBACK`), y función escalar `FN_DIAS_SIN_CIERRE_TRAZABILIDAD`.
   * **Triggers (`07_triggers.sql`):** `TRG_DISPOSITIVO_GUARDAR_HISTORIAL` (`AFTER UPDATE` que sella `fecha_fin` del estado anterior e inserta nueva secuencia en `HISTORIAL_ESTADO`) y `TRG_PREVENIR_CIERRE_SIN_DESTINO_FINAL` (bloquea cierre sin destino válido, cumpliendo `RN-08`).
   * **Banco de Pruebas ACID (`08_transacciones.sql`):** Demostración comparativa de **Caso A** (`COMMIT` atómico exitoso), **Caso B** (error forzado con `ROLLBACK` total sin datos corruptos) y **Caso C** (mismo fallo **sin transacción**, evidenciando inconsistencia parcial en `MOVIMIENTO` vs `INVENTARIO`).
4. **Capa de Datos Dual en FastAPI (`backend/app/database.py`):**
   * `AdaptableCursor.execute()` traduce automáticamente `?` $\to$ `%s` y `datetime('now')` $\to$ `NOW()` cuando `DATABASE_URL` apunta a PostgreSQL RDS.
   * Migración segura automática (`ALTER TABLE dispositivo ADD COLUMN activo ...`) al inicializar el servidor.

---

## 3. Posibles Preguntas de los Profesores (Defensa) y Respuestas Clave

1. **¿Qué es una entidad débil en su modelo EER y cómo corrigieron `DETALLE_MOVIMIENTO` tras la Fase 1?**  
   * **Respuesta:** Una entidad débil no puede identificarse por sí sola y depende de una entidad fuerte propietaria. `DETALLE_MOVIMIENTO` depende de `MOVIMIENTO`. En Fase 1 faltaba su discriminador en el diagrama Chen; lo corregimos agregando la clave parcial (`numero_linea` / `id_dispositivo`) con subrayado discontinuo en el EER y clave primaria compuesta `(id_movimiento, id_dispositivo)` en el DDL físico.

2. **Explique cómo funciona su trigger `TRG_DISPOSITIVO_GUARDAR_HISTORIAL` sin perder el historial previo.**  
   * **Respuesta:** Es un trigger `AFTER UPDATE` sobre `DISPOSITIVO`. Verifica `IF UPDATE(id_estado_actual)`. Primero busca en `HISTORIAL_ESTADO` la fila activa del dispositivo (`WHERE fecha_fin IS NULL` y estado diferente al nuevo) y le asigna `fecha_fin = SYSDATETIME()`. Inmediatamente después inserta una nueva fila con `numero_secuencia = MAX + 1` y `fecha_fin = NULL`, dejando un rastro cronológico inmutable sin huecos ni sobrescrituras.

3. **¿Qué demuestra exactamente el "Caso C" en su script `08_transacciones.sql`?**  
   * **Respuesta:** Demuestra qué ocurre cuando **no** existe atomicidad transaccional (`BEGIN TRAN ... COMMIT/ROLLBACK`): si una transferencia logra insertar la cabecera en `MOVIMIENTO` pero falla al actualizar `INVENTARIO`, la base de datos queda en estado inconsistente (dice que el equipo salió en movimiento, pero el inventario sigue en el centro origen). Al compararlo con el Caso B (`ROLLBACK`), se demuestra empíricamente la propiedad **A (Atomicidad)** y **C (Consistencia)** de ACID.

4. **¿Hasta qué forma normal está normalizado su esquema y por qué?**  
   * **Respuesta:** Todas las tablas transaccionales están normalizadas hasta **3FN (Tercera Forma Normal) y BCNF**, eliminando dependencias parciales y transitivas (por ejemplo, extrayendo `MARCA` $\to$ `MODELO_DISPOSITIVO` $\to$ `CATEGORIA_DISPOSITIVO`, y separando `PERSONA` de sus roles). La única denormalización controlada y justificada es `id_estado_actual` e `id_centro_actual` en `DISPOSITIVO` para acelerar consultas de dashboard ($O(1)$ sin joins masivos), sincronizada automáticamente por triggers.

5. **¿Cómo previenen inyecciones SQL si no utilizan SQLAlchemy ORM en el backend?**  
   * **Respuesta:** Toda consulta en `devices.py`, `auth.py` y `network.py` utiliza **sentencias parametrizadas** (`?` en SQLite traducido a `%s` en `psycopg2` mediante `AdaptableCursor`), jamás concatenación directa de strings con entrada del usuario. Incluso en ordenamiento dinámico (`sort`), validamos estrictamente contra una lista blanca de columnas permitidas (`SORT_WHITELIST`).

6. **¿Qué problema técnico tuvieron con PostgreSQL RDS al insertar dispositivos y cómo lo resolvieron?**  
   * **Respuesta:** SQLite devuelve el ID generado en `cursor.lastrowid`, pero PostgreSQL con `psycopg2` retorna `None`. Resolvimos esto detectando el motor con `is_postgres()` y añadiendo la cláusula `RETURNING id_dispositivo` en las inserciones para recuperar la clave primaria recién creada de forma segura y devolverla en la cabecera `Location` (`CP-02`).

7. **¿Por qué su endpoint `DELETE` en la API realiza una baja lógica en lugar de borrar la fila?**  
   * **Respuesta:** Por la regla de negocio `RN-01` (historial obligatorio) y el caso de prueba `CP-04` (integridad referencial). Borrar físicamente un dispositivo eliminaría su historial de custodia y trazabilidad ambiental. Con baja lógica (`activo = 0` y evento estado `8`), el equipo desaparece de listas operativas activas (`solo_activos=true`), pero permanece auditable.

8. **¿Qué diferencia práctica existe entre sus vistas `VW_DISPOSITIVOS_ESTADO_ACTUAL` y `VW_INVENTARIO_CENTRO_ESTADO`?**  
   * **Respuesta:** `VW_DISPOSITIVOS_ESTADO_ACTUAL` ofrece trazabilidad unitaria de cada dispositivo (código QR, centro actual, días en ese estado y bandera `trazabilidad_cerrada` 'SÍ'/'NO'). En cambio, `VW_INVENTARIO_CENTRO_ESTADO` es una vista agregada volumétrica (`GROUP BY`) para control gerencial de bodegas: muestra cuántos equipos y cuántos kilogramos totales existen por centro y por estado.

9. **¿Cómo protege el trigger `TRG_PREVENIR_CIERRE_SIN_DESTINO_FINAL` las reglas de negocio?**  
   * **Respuesta:** Impide que un usuario o aplicación marque un dispositivo como `TRAZABILIDAD_CERRADA` si no existe un registro válido vinculado en `DESTINO_FINAL` (cumpliendo `RN-08`), lanzando un `THROW` / `RAISERROR` que aborta el cambio y obliga a registrar el acta o certificado de cierre.

10. **¿Cómo se relaciona su base de datos con el módulo matemático (Edmonds-Karp)?**  
    * **Respuesta:** El esquema incluye las tablas dedicadas `NODO_RED`, `ARISTA_RED`, `ESCENARIO_RED`, `ESCENARIO_ARISTA`, `RESULTADO_FLUJO` y `RESULTADO_ARISTA`. El endpoint `/api/v1/network/optimize-flow` lee directamente las aristas activas y sus capacidades (`capacidad_max_kg`) desde la BD para construir el grafo y devolver los resultados (`CP-09`).
