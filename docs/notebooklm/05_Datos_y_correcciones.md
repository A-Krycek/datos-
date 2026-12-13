# Bases de datos · Qué se diseñó, qué ejecuta la aplicación y cómo defenderlo

**Pregunta de apertura. ¿Por qué aparecen 51, 11, 12, 13, 14 o 16 tablas?** El script académico de SQL Server de fase 3 declara 51 tablas. Las once entidades funcionales del prototipo son rol_sistema, usuario, categoria_dispositivo, centro_acopio, lote, estado_dispositivo, dispositivo, historial_estado, evaluacion_tecnica, destino_final y evidencia. La migración inicial añade auditoria_eventos, que suma doce. El ejecutor registra versiones en schema_migrations. Con v001 y v002 se esperan trece tablas contando el control técnico. La migración v003 añade arista_red y eleva el total a catorce. v004 añade movimiento y detalle_movimiento. v005 incorpora columnas de control, perfil y evaluación sin crear tablas. El total previsto es 16, incluidas las tablas técnicas. Comprobar el catálogo del entorno antes de afirmar su estado real.

## Corrección del 19 de octubre

El diagrama entidad-relación extendido (EER) describe significado y cardinalidad. En la entrega de SQL Server se identifica DETALLE_MOVIMIENTO con la clave del movimiento y la clave parcial numero_linea. La línea 1 puede aparecer en los movimientos 10 y 11. Repetir (10, 1) viola la clave primaria. Repetir el mismo dispositivo en dos líneas de un movimiento también está restringido por la unicidad de (id_movimiento, id_dispositivo). Se comprueba en 01_DDL.sql, bloque 7.2. La otra corrección pedía sustituir términos comerciales ajenos al caso por términos del dominio RAEE. Comparar el informe con el modelo y la retroalimentación.

## Normalización e integridad

1. Primera forma normal. Una fila por asociación de evidencia, evitando listas de archivos en una celda.
2. Segunda forma normal. En el detalle con clave compuesta, la fecha general del movimiento depende del movimiento y pertenece al encabezado.
3. Tercera forma normal. En dispositivo, id_centro_actual puede referenciar el centro. Repetir la dirección del centro generaría una dependencia transitiva cuando el centro determina la dirección.
4. Para demostrar la forma normal de Boyce-Codd (BCNF) comprobar que todo determinante de una dependencia funcional no trivial es superclave. Para tercera forma normal se admite también que el atributo dependiente sea parte de alguna clave candidata. Enumerar claves y dependencias de cada tabla antes de generalizar.

**Cómo demostrar atomicidad.** En SQL Server académico, registrar el saldo inicial de origen y destino, provocar un fallo entre ambos cambios en la transacción de laboratorio y confirmar que ROLLBACK restaura los saldos. Comparar con COMMIT. Aislamiento requiere una prueba adicional con dos sesiones que compitan por el mismo equipo. Durabilidad requiere leer el dato confirmado desde otra sesión tras recuperación. La prueba de transferencia en SQL Server no acredita persistencia de manifiestos en la API.

**Cómo defender un índice.** Elegir una búsqueda repetida sobre historial por equipo y secuencia. En una copia aislada revisar primero los índices existentes. Comparar el mismo filtro, datos y resultado con dos planes de ejecución. Anotar filas, lecturas lógicas y mediana de varias ejecuciones. Si el conjunto es pequeño un recorrido completo puede ser razonable. Documentar el costo adicional de escritura.

## Consulta de control de PostgreSQL

Ejecutar en una conexión autorizada al esquema de la aplicación. El resultado esperado para una base recién migrada es versiones 1 a 5, diez referencias de la segunda migración y otras ocho de v004 en PostgreSQL. Las bases ampliadas pueden tener más restricciones.

```sql
SELECT version FROM schema_migrations ORDER BY version;
SELECT table_name FROM information_schema.tables
WHERE table_schema = 'public' AND table_type = 'BASE TABLE' ORDER BY table_name;
SELECT conrelid::regclass AS tabla, conname, convalidated
FROM pg_constraint WHERE contype = 'f' AND connamespace = 'public'::regnamespace
ORDER BY tabla, conname;
```

**Fuentes de defensa.** archivo_academico/database/sql_server/fase3_grupo8, produccion/microservices/shared/migrations y docs/memoria_tecnica/RETROALIMENTACION_DOCENTE_BDD_19_OCT.md. El primer script académico elimina BD_ECORAEE_CLOUD si existe. Usar una instancia de laboratorio descartable y verificar el destino antes de ejecutarlo.
