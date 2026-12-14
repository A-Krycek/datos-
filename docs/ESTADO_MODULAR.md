# EcoRAEE Cloud · Versión modular v005

**Para estudiar**, empieza por el [repaso de 45 minutos](notebooklm/00_Empezar_aqui.md). Base de código 394a3d0 con la mejora de [etiquetas QR](historial/ETIQUETAS_QR.md). El esquema sigue en v005. Las revisiones 18 y 20 reforzaron la interfaz y el día de cierre en Ecuador. La 21 incorporó políticas de escalado para los cuatro servicios con mínimo y máximo de una tarea por defecto.

Revisión del 13 de diciembre de 2026. Estas instrucciones corresponden a [produccion](../produccion/README.md). El monolito de Parte II y el modelo de 51 tablas de SQL Server se conservan como entregables independientes.

La [migración v005](../produccion/microservices/shared/migrations/v005_web.py) incorpora control de edición simultánea, datos del perfil, versión de sesión y campos del dictamen. El total sigue en 16 tablas. Consulta las [correcciones web y pruebas](historial/CORRECCIONES_WEB_V005.md) antes de actualizar una instalación existente.

## Etapa 4 · Cómo demostrar el expediente

Usa la [guía local](guias_ejecucion_e_infraestructura/01_COMO_LEVANTAR_PROYECTO_EN_LOCAL_PASO_A_PASO.md). Prepara dos usuarios distintos y una imagen de ensayo. En la pestaña Red comprueba el método, la ruta y el estado HTTP sin mostrar el token. Las rutas de la tabla parten de `/api/v1/devices`.

| Paso | Responsable en el portal | Prueba |
|---|---|---|
| Registrar | Administración u operación | Crear un QR único y subir una foto. Recargar y comprobar que se recupera. El alta y la carga son peticiones separadas. Si falla la segunda, reintentar la foto sobre el mismo equipo. |
| Evaluar | Técnico | POST /evaluations requiere encendido, diagnóstico e identificador de operación. Para donar, seleccionar clase 1, encendido correcto y marcar la autorización. Probar también con administrador y esperar 403. |
| Trasladar | Administración o logística | POST /movements guarda la salida. GET /movements recupera el manifiesto. POST /movements/{id}/deliver confirma la recepción. |
| Cerrar | Administración o logística | POST /final-destination con fecha entre registro y hoy, receptor, certificado y observaciones. El servicio verifica al menos una fotografía legible y su hash. Reingresar y verificar el mismo QR, centro, último dictamen y destino. |

La transición genérica solo permite pasar de registrado a recolectado. El cierre requiere evidencia, dictamen compatible y ausencia de un traslado abierto. Volver a cerrar debe dar 409. Desde la [revisión 17](historial/AUDITORIA_Y_CORRECCIONES_SEGURIDAD_2026-12-13.md), auditoría consulta los expedientes y los informes. El rol carece de permisos de cierre y eliminación de evidencias.

**Criterio adoptado para el piloto.** La clasificación 1 con encendido correcto y reutilización aprobada admite donación (destino 1). La 2 exige reevaluar después de reparar. La 3 admite reciclaje (2). La 4 admite reciclaje o destrucción (3). Confirmar el catálogo con el docente antes de usarlo como política institucional. Los registros históricos sin dictamen formal requieren revisión humana.

## Etapa 5 · Cómo defender una transferencia

La [migración v004](../produccion/microservices/shared/migrations/v004_custody.py) añade movimiento y detalle_movimiento. La combinación de movimiento y número de línea identifica el detalle. Una restricción adicional impide repetir un equipo dentro del manifiesto. La base modular limpia suma 16 tablas. La [matriz](memoria_tecnica/MATRIZ_CORRESPONDENCIA_DATOS.md) separa los modelos.

En una instalación nueva de desarrollo usar CEN-NORTE-01 → CEN-SUR-02. Son centros ficticios asociados a CAMPUS_MATRIZ y TALLER_LAB300 para ensayar el despacho. En AWS vincular los centros reales a una arista activa mediante nodo_logistico o el código de centro coincidente. Confirmar la ruta con esta consulta en PostgreSQL.

```sql
SELECT o.codigo_centro AS origen, t.codigo_centro AS destino, a.capacidad_max_kg
FROM arista_red a
JOIN centro_acopio o ON COALESCE(o.nodo_logistico, o.codigo_centro) = a.codigo_origen
JOIN centro_acopio t ON COALESCE(t.nodo_logistico, t.codigo_centro) = a.codigo_destino
WHERE a.activa = 1 AND o.activo = 1 AND t.activo = 1 AND o.id_centro <> t.id_centro;
```

El [servicio de custodia](../produccion/microservices/shared/custody.py) registra el peso de salida y referencia una foto de cada equipo. Descuenta capacidad semanal de la arista dirigida desde el lunes y reserva capacidad de llegada. La recepción cambia el centro de todos los equipos en una sola transacción. Duplicar un despacho pendiente o una recepción debe fallar. La reserva usa capacidad base de la arista. El escenario de contingencia es una simulación independiente. Una foto previa tampoco demuestra por sí sola una entrega física.

## Etapa 6 · Cómo reproducir el indicador

Comparar GET /api/v1/devices/stats/dashboard con esta consulta. Incluye los equipos activos desde el inicio, también los pendientes. Excluye bajas lógicas. El último destino determina el numerador. Destrucción y pendientes explican por qué las dos tasas pueden sumar menos de 100 %.

```sql
WITH activos AS (
  SELECT d.peso_kg, (SELECT f.id_tipo_destino FROM destino_final f
    WHERE f.id_dispositivo = d.id_dispositivo ORDER BY f.id_destino DESC LIMIT 1) AS tipo
  FROM dispositivo d WHERE d.activo = 1
)
SELECT COUNT(*) AS equipos, COALESCE(SUM(peso_kg), 0) AS kg,
       COALESCE(ROUND(100.0 * COUNT(*) FILTER (WHERE tipo = 1) / NULLIF(COUNT(*), 0), 1), 0) AS donacion_pct,
       COALESCE(ROUND(100.0 * COUNT(*) FILTER (WHERE tipo = 2) / NULLIF(COUNT(*), 0), 1), 0) AS reciclaje_pct
FROM activos;
```

En dos recorridos de Chrome con PostgreSQL aislado se observó una donación entre seis equipos (16,7 %) y después dos entre siete (28,6 %). Esta tasa mide destinos registrados. Verificar el aprovechamiento social requiere seguimiento con los receptores.

## Etapa 7 · Qué comprobar en AWS

1. Ihair verifica el respaldo, la versión de RDS y el acceso al origen con la [guía general](guias_ejecucion_e_infraestructura/02_COMO_LEVANTAR_INFRAESTRUCTURA_AWS_DESDE_CERO.md). Para staging y prod preparar dominio, certificado y DNS. Confirmar que solo CloudFront llegue al listener y que haya cuatro destinos sanos. [Control del origen ALB](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/restrict-access-to-load-balancer.html).
2. Matias confirma migraciones 1 a 5, rutas y permisos de eco_auth, eco_devices, eco_evidences y eco_network. Verificar que cada tarea use su usuario y denegar lecturas ajenas en el laboratorio. Revisar privilegios heredados si ya existían esos usuarios. [Usuarios IAM de RDS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.DBAccounts.html).
3. Daniel publica la versión web compatible y repite el recorrido por CloudFront. El backend firma el informe. Comprobar un rechazo sin firma y la respuesta autorizada. Verificar en DynamoDB los eventos de foto y destino del mismo QR. SHA-256 detecta discrepancias con el metadato. Para confirmar procedencia conservar también el hash original por un canal independiente. [Autorización de la API](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-property-httpapi-httpapiauth.html).

**Evidencia pendiente.** La validación local de plantillas, los permisos ensayados en PostgreSQL con un rol simulado y las pruebas de Lambda con dobles de prueba cubren partes del diseño. Se observó el portal en AWS. Falta confirmar los permisos efectivos, el cifrado y la conciliación de los cuatro informes con acta. Ver [pruebas en AWS y límites](notebooklm/08_Pruebas_y_brechas.md). Registrar los resultados en la [guía por estudiante](guias_ejecucion_e_infraestructura/04_GUIA_AWS_POR_ESTUDIANTE.md).
