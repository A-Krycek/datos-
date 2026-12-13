# Demostración de EcoRAEE Cloud en AWS · Grupo 8

Antes de grabar, completar el paso 7 de la [guía general](../guias_ejecucion_e_infraestructura/02_COMO_LEVANTAR_INFRAESTRUCTURA_AWS_DESDE_CERO.md) y la bitácora de la [guía por integrante](../guias_ejecucion_e_infraestructura/04_GUIA_AWS_POR_ESTUDIANTE.md). Abrir las consolas necesarias con sesiones personales, ocultar secretos y preparar un equipo ficticio. La aplicación debe estar en línea durante la grabación.

**Antes de presentar el cierre como funcional**, comprobar que la evaluación y el destino se guardan en sus tablas, que llega FINAL_DESTINATION_RECORDED y que el informe del mismo QR indica CERRADO_CERTIFICADO. Los formularios revisados envían cambios de estado. Si persiste esa diferencia, registrar el caso pendiente y distinguir la prueba directa de API de la demostración desde el portal.

| Tiempo | Quién | Qué demostrar en vivo |
|---|---|---|
| 0:00–1:00 | Ihair | Explicar en Lucidchart el cambio desde el monolito. Mostrar la ruta de CloudFront al balanceador y a los cuatro servicios ECS Fargate. |
| 1:00–3:30 | Daniel | Desde la raíz pública de CloudFront, iniciar sesión, registrar un QR, mostrar vista previa, guardar, editar el equipo y volver a abrir la foto. Explicar su aporte a la interfaz. |
| 3:30–5:30 | Matias | Consultar ese QR en PostgreSQL, mostrar el historial y la clave del objeto de S3. Explicar su migración y comparar la capacidad de dos escenarios identificando el origen del grafo. |
| 5:30–6:30 | Daniel | Mostrar evaluación, destino y expediente integrado. Usar un segundo registro ficticio para demostrar la baja. |
| 6:30–8:30 | Ihair | Explicar su despliegue. Mostrar etiqueta en ECR, servicios y destinos sanos, foto privada en S3, evento del mismo QR en DynamoDB, invocaciones Lambda y reporte de API Gateway. |
| 8:30–9:30 | Equipo | Mostrar permisos de un rol, métrica y registro en CloudWatch. Explicar una corrección verificable frente a la entrega anterior y quién controla el cierre de recursos. |

Quedan 30 segundos de margen hasta el máximo de 10 minutos. Adjuntar código, diagrama final de Lucidchart y evidencias de recursos y configuraciones. Conservar el video y las pruebas antes del cierre autorizado del entorno.
