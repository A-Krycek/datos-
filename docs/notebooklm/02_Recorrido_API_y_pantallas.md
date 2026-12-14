# Del formulario al destino · Guía de demostración local

Una API es el contrato con el que la interfaz envía y consulta datos. En local, el navegador abre http://127.0.0.1:8080/app/ y Nginx reenvía las solicitudes. El prefijo de todas las rutas de esta tabla es /api/v1. En AWS la web abre en la raíz de CloudFront y el balanceador distribuye las peticiones. El puerto 8000 de la Parte II corresponde al monolito histórico.

**Cómo usar esta tabla.** En el portal modular v005 el técnico registra el dictamen. Administración o logística confirma el destino. El auditor puede leer el expediente y el informe. La transición genérica solo permite pasar de registrado a recolectado. Verifica el mismo QR en evaluacion_tecnica y destino_final. La ficha 08 separa el hallazgo histórico de la corrección.

| Paso | Operación y responsable | Qué comprobar |
|---|---|---|
| Ingreso | POST /auth/login y GET /auth/me, autenticación en 8001 | Identidad y rol correctos. Ocultar credenciales y token de sesión. |
| Cuenta | POST /auth/me y POST /auth/password | Verificar persistencia al volver a entrar y rechazo del token anterior al cambio de clave. |
| Edición | PATCH /devices/{qr} | Enviar revision y campos cambiados. Si otra sesión ya guardó, esperar 409 y leer la versión actual. |
| Salida | POST /auth/logout | La versión de sesión aumenta y los tokens anteriores de esa cuenta pierden validez. |
| Preparación | GET /devices/centers y GET /devices/batches, dispositivos en 8002 | Centro activo y lote válido si se vincula. |
| Alta | POST /devices | Guardar un QR de ensayo único y recuperar el dispositivo tras recargar. Repetir el QR debe producir conflicto 409. |
| Foto | POST /evidences/upload/{codigo_qr} y GET /evidences/list/{codigo_qr}, evidencias en 8003 | Ver la miniatura antes de guardar y descargar la imagen guardada desde otra sesión autorizada. Son dos pruebas distintas. |
| Evaluación | POST /devices/evaluations | Comprobar diagnóstico, encendido, técnico y autorización expresa de donación para clase 1 con encendido correcto. Reintentar con la misma operación debe conservar un único dictamen. |
| Logística | GET /network/optimize-flow?escenario=BASE, red en 8004 | Verificar la respuesta de red y comparar con CONTINGENCIA. Comprueba origen_datos y las filas activas. Si la consulta falla, el portal muestra N/D. El manifiesto se recupera desde la base. |
| Traslado | POST y GET /devices/movements y POST /devices/movements/{id}/deliver | Usar administración o logística, foto, dos centros y ruta activa. Verificar la reserva de capacidad y la ubicación tras recibir. |
| Indicadores | GET /devices/stats/dashboard | Comparar población activa y cierres por destino. |
| Cierre | POST /devices/final-destination y GET /devices/{qr}/traceability | Verificar certificado, receptor y secuencia de estados. |
| Integración | GET /devices/{qr}/full-dossier | Revisar service_status de evidencias y red antes de interpretar una lista vacía. |

## Cómo pasar de la etiqueta al expediente

1. Guarda un equipo con foto o elige **Detalle y QR** en el inventario. La etiqueta contiene el enlace del portal con un fragmento como `#qr=QR-UIDA-PC-001`. Bajo el símbolo aparecen el código y el modelo para cotejarlos a simple vista.
2. Descarga el PNG o imprime la etiqueta. En **Trazabilidad → Escanear QR** usa la cámara con permiso o selecciona una imagen. El navegador lee los píxeles localmente. El archivo de lectura se descarta y las evidencias del equipo se conservan.
3. Abre el enlace con otra sesión. Tras autenticarte, el portal busca el identificador exacto en el inventario autorizado. Una serie coincidente con un QR inexistente no permite sustituirlo. Las series siguen disponibles para búsqueda manual.
4. Para una demostración entre dispositivos imprime desde la dirección HTTPS publicada. Una etiqueta de localhost apunta al dispositivo desde el que se escanea. Si el dominio cambia, verifica la continuidad de las etiquetas impresas.

**Caso de fecha.** Un alta del 13 de diciembre a las 20 h en Ecuador continental corresponde al 14 a la 1 h UTC. El servicio de dispositivos convierte los instantes al día de Guayaquil antes de validar que la entrega esté entre el alta y hoy, ambos incluidos. Así se puede cerrar el mismo día local sin admitir fechas futuras.

## Quién hace cada operación después de la revisión 17

| Operación sobre el expediente | Perfiles admitidos por la API |
|---|---|
| Crear lote o registrar equipo | Administración y operación |
| Editar ficha o cargar evidencia | Administración, operación y técnico |
| Evaluar | Técnico |
| Trasladar, confirmar recepción o registrar destino | Administración y logística |
| Consultar el informe de cumplimiento | Administración, logística y auditoría |
| Dar de baja o eliminar evidencia cuando el estado lo permite | Administración |

La separación de funciones impide que la misma función de auditoría registre la operación que debe comprobar. El permiso de un perfil también está sujeto al estado del equipo. En la demostración, distingue un botón desactivado de una denegación comprobada por el servidor.

**Ejercicio para Daniel.** Abre las herramientas del navegador, pestaña Red. Selecciona la petición del alta y compara el QR devuelto con el de la consulta posterior. Si falla la subida de la imagen, comprueba si ya se creó el equipo antes de repetir el registro. Un duplicado rechazado puede indicar que la primera operación ya se confirmó.

**Ejercicio para Matias.** Busca el QR en dispositivo, historial_estado, evidencia y destino_final. Comprueba el orden por numero_secuencia. Si hay dos estados y tres fotos, unir ambos conjuntos únicamente por equipo puede producir seis filas. Cuenta estados y evidencias por separado antes de agregarlos.

**Ejercicio para Ihair.** Contrasta los cuatro resultados de salud con el servicio esperado y el estado de la base. Si el balanceador responde con su mensaje genérico, todavía falta verificar el destino. Si el registro se confirmó pero la auditoría de nube está vacía, revisa delivery_mode en auditoria_eventos.

**Dónde mirar.** En produccion/frontend/vanilla, index.html contiene formularios, app.js coordina peticiones y vista previa, qr.js gestiona la etiqueta y el lector, styles.css controla presentación y config.js define destinos públicos. En produccion/microservices, cada servicio expone app/main.py. La configuración, seguridad, acceso a datos y eventos compartidos están en shared. Las funciones asíncronas se encuentran en produccion/serverless/functions.
