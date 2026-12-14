# Demostración de EcoRAEE Cloud en AWS · Grupo 8

Antes de grabar, completar el paso 7 de la [guía general](../guias_ejecucion_e_infraestructura/02_COMO_LEVANTAR_INFRAESTRUCTURA_AWS_DESDE_CERO.md) y la bitácora de la [guía por integrante](../guias_ejecucion_e_infraestructura/04_GUIA_AWS_POR_ESTUDIANTE.md). Abrir las consolas necesarias con sesiones personales, ocultar secretos y preparar un equipo ficticio. La aplicación debe estar en línea durante la grabación.

**Hallazgo de la primera consulta en AWS.** Cuatro actas figuraban en el portal con el informe todavía en seguimiento. Repetir el caso con la [ficha 08](../notebooklm/08_Pruebas_y_brechas.md). Si la discrepancia continúa, mostrar el resultado real y explicar la comprobación pendiente.

**Antes de presentar el cierre como funcional**, comprobar que la evaluación y el destino se guardan en sus tablas, que llega FINAL_DESTINATION_RECORDED y que el informe del mismo QR indica CERRADO_CERTIFICADO. Cambiar de administrador a técnico para el dictamen y volver al administrador para registrar el destino. Mostrar el resultado tras recargar.

| Tiempo | Quién | Qué demostrar en vivo |
|---|---|---|
| 0:00–1:00 | Ihair | Explicar en Lucidchart el cambio desde el monolito. Mostrar la ruta de CloudFront al balanceador y a los cuatro servicios ECS Fargate. |
| 1:00–3:30 | Daniel | Desde la raíz pública de CloudFront, iniciar sesión, registrar un equipo con vista previa, guardar, descargar la etiqueta, leerla en Trazabilidad y recuperar la foto. Explicar su aporte a la interfaz. |
| 3:30–5:30 | Matias | Consultar ese QR en PostgreSQL, mostrar el historial y la clave del objeto de S3. Explicar su migración y comparar la capacidad de dos escenarios identificando el origen del grafo. |
| 5:30–6:30 | Daniel | Mostrar evaluación, destino y expediente integrado. Usar un segundo registro ficticio para demostrar la baja. |
| 6:30–8:30 | Ihair | Explicar su despliegue. Mostrar etiqueta en ECR, servicios y destinos sanos, foto privada en S3, evento del mismo QR en DynamoDB, invocaciones Lambda y reporte de API Gateway. |
| 8:30–9:30 | Equipo | Mostrar permisos de un rol, métrica y registro en CloudWatch. Explicar una corrección verificable frente a la entrega anterior y quién controla el cierre de recursos. |

Quedan 30 segundos de margen hasta el máximo de 10 minutos. Adjuntar código, diagrama final de Lucidchart y evidencias de recursos y configuraciones. Conservar el video y las pruebas antes del cierre autorizado del entorno.
