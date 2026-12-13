# Del formulario al destino · Guía de demostración local

Una API es el contrato con el que la interfaz envía y consulta datos. En local, el navegador abre http://127.0.0.1:8080/app/ y Nginx reenvía las solicitudes. El prefijo de todas las rutas de esta tabla es /api/v1. En AWS la web abre en la raíz de CloudFront y el balanceador distribuye las peticiones. El puerto 8000 de la Parte II corresponde al monolito histórico.

| Paso | Operación y responsable | Qué comprobar |
|---|---|---|
| Ingreso | POST /auth/login y GET /auth/me, autenticación en 8001 | Identidad y rol correctos. Ocultar credenciales y token de sesión. |
| Preparación | GET /devices/centers y GET /devices/batches, dispositivos en 8002 | Centro activo y lote válido si se vincula. |
| Alta | POST /devices | Guardar un QR de ensayo único y recuperar el dispositivo tras recargar. Repetir el QR debe producir conflicto 409. |
| Foto | POST /evidences/upload/{codigo_qr} y GET /evidences/list/{codigo_qr}, evidencias en 8003 | Ver la miniatura antes de guardar y descargar la imagen guardada desde otra sesión autorizada. Son dos pruebas distintas. |
| Evaluación | POST /devices/evaluations | Comprobar diagnóstico, usuario y regla de donación. |
| Logística | GET /network/optimize-flow?escenario=BASE, red en 8004 | Repetir con CONTINGENCIA y comparar capacidad y aristas críticas. |
| Cierre | POST /devices/final-destination y GET /devices/{qr}/traceability | Verificar certificado, receptor y secuencia de estados. |
| Integración | GET /devices/{qr}/full-dossier | Revisar service_status de evidencias y red antes de interpretar una lista vacía. |

**Ejercicio para Daniel.** Abre las herramientas del navegador, pestaña Red. Selecciona la petición del alta y compara el QR devuelto con el de la consulta posterior. Si falla la subida de la imagen, comprueba si ya se creó el equipo antes de repetir el registro. Un duplicado rechazado puede indicar que la primera operación ya se confirmó.

**Ejercicio para Matias.** Busca el QR en dispositivo, historial_estado, evidencia y destino_final. Comprueba el orden por numero_secuencia. Si hay dos estados y tres fotos, unir ambos conjuntos únicamente por equipo puede producir seis filas. Cuenta estados y evidencias por separado antes de agregarlos.

**Ejercicio para Ihair.** Contrasta los cuatro resultados de salud con el servicio esperado y el estado de la base. Si el balanceador responde con su mensaje genérico, todavía falta verificar el destino. Si el registro se confirmó pero la auditoría de nube está vacía, revisa delivery_mode en auditoria_eventos.

**Dónde mirar.** En produccion/frontend/vanilla, index.html contiene formularios, app.js coordina peticiones y vista previa, styles.css controla presentación y config.js define destinos públicos. En produccion/microservices, cada servicio expone app/main.py. La configuración, seguridad, acceso a datos y eventos compartidos están en shared. Las funciones asíncronas se encuentran en produccion/serverless/functions.
