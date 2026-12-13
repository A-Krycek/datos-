# EcoRAEE Cloud · Correcciones de la web v005

13 de diciembre de 2026 · [Auditoría previa](PRUEBAS_WEB_2026-12-13.md) · [Estado modular](../ESTADO_MODULAR.md)

El riesgo principal era guardar una evaluación o un acta en otro expediente. En la prueba de aceptación se prepararon dos equipos del mismo lote. Al alternar entre los QR y cambiar de pantalla se conservaron los campos de cada borrador. Tras reingresar, solo el equipo seleccionado tenía certificado. El segundo seguía abierto.

## Cambios respecto a la auditoría

| Hallazgos | Cambio observable |
|---|---|
| WEB-01 y WEB-02 | Taller y destino exigen elegir un QR. Los borradores son independientes por formulario y QR, duran hasta cerrar o cambiar sesión, recargar o perder la elegibilidad. El cierre pide confirmar QR, receptor y acta. |
| WEB-03, WEB-04 y WEB-13 | El perfil se valida y persiste. Cambiar la contraseña exige la anterior e invalida los tokens previos. Salir o cambiar de usuario limpia formularios, fotos y borradores. |
| WEB-05 y WEB-19 | La web comprueba la lectura de la imagen. Evidencias verifica formato y decodificación, hasta 5 MiB y 25 megapíxeles, sin animación. Al cerrar se recupera al menos una foto legible y se compara su SHA-256. Una carga interrumpida se retoma desde el alta o con «Foto pendiente» en el catálogo. Este indicador refleja los metadatos, la comprobación de los bytes se hace al cierre. |
| WEB-06 y WEB-17 | La edición envía los cambios y la revisión leída. Ante un 409 se debe reabrir la ficha actualizada. Alta y edición aceptan de 0,05 a 300 kg con dos decimales como máximo. |
| WEB-07 y WEB-08 | El taller bloquea el doble envío. Repetir la misma operación del mismo técnico con los mismos datos conserva un solo dictamen. La pieza y su condición quedan en la evaluación y se muestran en trazabilidad. No se gestiona stock de repuestos. |
| WEB-09 y WEB-29 | La autorización de donación se marca expresamente. Requiere equipo reutilizable, encendido correcto y diagnóstico real. El cierre comprueba el último dictamen. |
| WEB-10 y WEB-18 | Los campos desconocidos quedan vacíos. Cancelar descarta el formulario completo. Si el equipo ya se creó, cancelar la carga conserva el registro en el catálogo. |
| WEB-11, WEB-12 y WEB-20 | Código de lote, motivo de transición y observaciones de cierre rechazan espacios en blanco. Se protege también el código de lote en la base. |
| WEB-14 a WEB-16 y WEB-21 | Desde el lote se preseleccionan lote y centro. El catálogo filtra por identificador de lote y usa categorías reales. La tarjeta advierte el exceso de unidades y peso para conciliarlo. |
| WEB-22 a WEB-24 | Las acciones dependen del rol y estado. El menú móvil es plegable. Los diálogos retienen el foco y permiten cancelar con Escape. Los avisos dejan pasar los clics. |
| WEB-25 a WEB-28 | Los ejemplos del portal usan expedientes existentes. Se indican límites y formato de QR, se muestran caracteres especiales sin doble conversión y Enter ejecuta el rastreo. |
| WEB-30 | La cabecera indica el estado de autenticación. El grafo y la galería comunican sus propios errores. |

## Actualización de una instalación existente

1. Respaldar la base y las evidencias. Conservar el archivo de entorno. Usar la misma carpeta y proyecto de Compose de la instalación anterior. Evitar borrar los volúmenes.
2. Reconstruir los servicios con las dependencias de autenticación y evidencias. El servicio migrate aplica la [versión 5](../../produccion/microservices/shared/migrations/v005_web.py) antes del arranque. Para el entorno local, desde la raíz y con Docker activo, ejecutar lo siguiente con los nombres de usuario y base de la configuración local.

```powershell
Set-Location produccion
docker compose up -d --build --wait
docker compose ps -a
docker compose exec -T postgres psql -U ecoraee_admin -d ecoraee_db -c "SELECT version FROM schema_migrations ORDER BY version"
```

3. Esperar versiones 1 a 5 y el contenedor de migración finalizado con código 0. Abrir [la aplicación local](http://127.0.0.1:8080/app/) si se conserva el puerto 8080. Recargar el frontend para usar el contrato actualizado.
4. Para AWS, ejecutar la migración con la provisión de roles SQL habilitada mediante `PROVISION_RDS_ROLES=1` en la tarea de migración. Verificar la comunicación de dispositivos con evidencias mediante `EVIDENCES_SERVICE_URL`. Coordinar el despliegue de los cuatro servicios y del frontend. Seguir la [guía por estudiante](../guias_ejecucion_e_infraestructura/04_GUIA_AWS_POR_ESTUDIANTE.md).

Los clientes de la API deben enviar `revision` en las ediciones, `encendido` y `operacion` en evaluaciones, y `observaciones` en el cierre. Conservar el identificador de operación al reintentar el mismo dictamen. Una operación nueva lleva un identificador distinto.

**Datos anteriores.** La migración conserva las filas. No reconstruye motivos, series, fotos ni encendido a partir de texto libre. Para donar con un dictamen antiguo sin encendido comprobado se requiere reevaluar. Revisar manualmente posibles cierres previos mal asignados y lotes sin código. Una rectificación histórica exige conservar el registro original y su justificación.

## Verificación local

Desde la raíz con el entorno de pruebas instalado se pueden repetir las comprobaciones de código y API.

```powershell
.\.venv\Scripts\python.exe -m ruff check produccion tests
.\.venv\Scripts\python.exe -m pytest -q
node --check produccion/frontend/vanilla/app.js
```

- Pasaron 20 pruebas automatizadas. La [suite de integración](../../tests/microservices/test_microservices_integration.py) incluye contraseña, caducidad de tokens, concurrencia, datos vacíos, piezas, reintentos, imagen truncada y bloqueo de cierre con fotografía dañada.
- En Chrome con Playwright, Compose, cuatro servicios y PostgreSQL aislados se probaron los cinco perfiles, edición en dos ventanas, doble clic, recuperación de fotos, borradores por QR, cierre, CP-04 y CP-14 del portal, desconexión del grafo y navegación con teclado y ventana móvil de 390 × 844. El recorrido de navegador se ejecutó por separado de pytest.
- Se repitió la migración en PostgreSQL y quedaron las versiones 1 a 5 sin duplicados. Para el lote sintético LOT-D2EE, PostgreSQL confirmó un dictamen por QR, un cierre en MOV-LOT-D2EE y ninguno en DEV-LOT-D2EE.
- La revisión cubre los 30 hallazgos mediante cambios de código y pruebas seleccionadas. No se ejecutó una prueba automatizada individual por hallazgo. Quedan pendientes una cuenta AWS real, teléfonos físicos, otros navegadores y pruebas de carga.

Se mantiene la posibilidad de usar una misma acta para varios equipos y el permiso de cierre del rol auditor. El exceso de lote genera una advertencia. Estas tres decisiones requieren validación del responsable del proceso antes de adoptar una política institucional.
