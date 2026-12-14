# Arquitectura en la nube · Decisiones que debe demostrar el grupo

**Recorrido según las plantillas.** El navegador obtiene el portal de CloudFront con origen S3 privado. Las rutas de las cuatro APIs llegan al balanceador de aplicaciones (ALB) que selecciona un grupo de destino por prefijo. Cada servicio ECS Fargate tiene una imagen en ECR y usa PostgreSQL en RDS. Las fotos se guardan en otro bucket S3. Las funciones de informe y auditoría tienen rutas separadas en API Gateway. SQS encola eventos para Lambda y DynamoDB conserva registros de auditoría. La plantilla 04 enlaza el validador S3 al recibir su ARN desde SAM. Verificar el evento en la cuenta.

## Cómo explicar el despliegue observado

En [CloudFront](https://d1h1oapukkaurm.cloudfront.net/) se verificaron la página, el código JavaScript, los estilos y los cuatro prefijos de salud. La ruta pública de cada servicio sigue el patrón `/api/v1/{servicio}/health`. Para atribuir el enrutamiento al balanceador de aplicaciones (ALB), enseña además sus reglas, sus cuatro grupos de destino y el estado de las tareas. Una respuesta correcta por sí sola no acredita la topología interna.

La web solicita el informe en `GET /api/v1/devices/reports/{qr}`. Dispositivos hace la llamada firmada al servicio del informe. Es una ruta distinta de la escritura del destino en PostgreSQL. Si hay acta y el informe indica `EN_SEGUIMIENTO`, aplica la comprobación de la [ficha 08](08_Pruebas_y_brechas.md).

## Preguntas de defensa

**¿Cómo sé que operan los cuatro servicios?** Mostrar la revisión de cada tarea, los cuatro grupos saludables y las respuestas de auth, devices, evidences y network con identidad propia y base conectada. El balanceador devuelve 403 cuando ninguna regla coincide.

**¿Qué puede actualizarse de manera independiente?** Hay cuatro definiciones de tarea e imágenes. El script del equipo publica las cuatro con una etiqueta compartida. Para probar independencia efectiva mostrar una revisión aislada, las otras tres revisiones y una consulta entre servicios antes y después. Los cambios del esquema compartido necesitan compatibilidad.

**¿Qué significa seguridad en este caso?** Diferenciar identidades existentes, roles con el nombre de cada integrante en `05_roles_equipo.yaml` (`EcoRAEE-Frontend-Daniel-dev`, `EcoRAEE-Backend-Ihair-dev`, `EcoRAEE-Data-Matias-dev`), roles de tareas ECS, usuarios SQL y roles del portal. Las políticas separan **Customer Managed Policies** (`EcoRAEE-Frontend-Daniel-Policy-dev`, `EcoRAEE-Backend-Ihair-Policy-dev`, `EcoRAEE-Data-Matias-Policy-dev`) y **AWS Managed Policies** (`AmazonECSTaskExecutionRolePolicy`, `CloudWatchReadOnlyAccess`). CloudFront usa lista de prefijos y cabecera de origen. En staging y prod el origen requiere HTTPS. Cada servicio obtiene su token IAM para RDS. API Gateway requiere firma y el backend firma el informe. Contrastar una acción permitida y una denegada por rol en AWS, y revisar el historial de **AWS CloudTrail**, antes de declarar mínimo privilegio efectivo.

**¿Qué demuestra una alerta?** Guardar la hora del evento, la entrada de registro, la métrica y el estado de la alarma. Las cuatro alarmas (`ALB5XXAlarm`, `RDSCpuAlarm`, `DLQMessagesAlarm`, `TraceabilityLambdaErrorsAlarm`) notifican a **Amazon SNS** (`EcoRAEEAlertsTopic`), y el panel de CloudWatch agrupa métricas de ALB, RDS y CPU/Memoria de los cuatro servicios ECS Fargate. Un error 401 de inicio de sesión no debería contarse como error 5xx del balanceador.

**¿Qué pasa al superar el 70 % de CPU?** La plantilla 04 configura una política de seguimiento de objetivo por cada uno de los cuatro servicios de Amazon Elastic Container Service (ECS). El indicador es la utilización media del procesador (CPU). Con mínimo 1 y máximo 1 no hay espacio para sumar tareas. Para demostrar crecimiento hay que autorizar el costo, revisar conexiones a la base, ampliar el máximo y observar tareas y métricas en una prueba controlada. El balanceador distribuye las solicitudes entre destinos saludables.

**¿Qué se respalda?** La plantilla declara PostgreSQL 16.16 en `db.t3.micro`, almacenamiento `gp3` cifrado y retención de un día (más snapshots manuales). En **DynamoDB** (`ecoraee-audit-events`) está activo **Point-in-Time Recovery (PITR)**. Las evidencias en **S3** tienen versionado habilitado y regla de **ciclo de vida** (`30` días a `STANDARD_IA`, `90` días a `GLACIER_IR`, `90` días expiración de versiones previas). No se activa replicación entre regiones (CRR) en laboratorio para evitar duplicar almacenamiento y transferencia, cubriendo la recuperación regional con IaC reproducible.

**¿Dónde se genera el QR?** En el navegador con archivos estáticos del portal. La etiqueta sigue funcionando mientras el dominio apunte a la aplicación y conserve el identificador. La consulta del expediente necesita conexión y acceso autorizado. Una prueba por la ruta local /app/ no demuestra que CloudFront publique la misma versión.

**¿Qué estrategias de caché y rendimiento existen?** CloudFront cachea los activos estáticos en ubicaciones de borde (`DefaultTTL: 60` s en demo, ampliable a 24 h con assets versionados en producción) y omite caché en `/api/*` y `/health` (`CachingDisabled`) para proteger la consistencia transaccional. Como mejora futura para producción, se propone caché TTL o **Amazon ElastiCache (Redis)** sobre catálogos de lectura frecuente y grafos estáticos de `network-service`.

## Disponibilidad y costo con números de práctica

Disponibilidad observada = minutos con operación correcta / minutos observados × 100. Si la consulta completa falló 6 minutos en una prueba de 120, se observó 95 %. Para un objetivo hipotético de 99,9 % en 30 días, el tiempo de caída admisible es 30 × 24 × 60 × 0,001 = 43,2 minutos. Un ensayo de dos horas no demuestra el cumplimiento mensual de un acuerdo de servicio (SLA).

La plantilla declara una tarea deseada por servicio y RDS en una zona. Comparar el tiempo de recuperación observado con el objetivo acordado y la pérdida de registros con la tolerable. Un balanceador no duplica automáticamente tareas ni bases de datos.

| Escenario de cálculo (`us-east-1`) | Desglose referencial de la arquitectura híbrida vigente | Costo estimado / justificación |
|---|---|---|
| **Laboratorio durante una jornada / mes de pruebas (~20 h activas con `teardown`)** | 4 tareas ECS Fargate (`0.25 vCPU / 512 MiB`), 1 ALB compartido, 1 RDS `db.t3.micro` `gp3`, 3 secretos en Secrets Manager, S3 + CloudFront + Lambda/SQS/DynamoDB bajo demanda. | **~$2.50 – $3.50 USD** por ciclo de laboratorio. Se evita NAT Gateway (**-$32.40 USD/mes**), se limita ECS a `Min=1, Max=1` y se ejecuta `teardown_aws_parte3` al terminar. |
| **Operación mensual continua (730 h/mes 24/7)** | Mismos recursos activos todo el mes (~$35.40 Fargate + ~$16.50–$18 ALB + ~$12.40–$15 RDS + $1.20 Secrets Manager + ~$1.50–$4 S3/CW/Serverless). | **~$67 – $75 USD/mes** brutos (antes de créditos AWS o capa gratuita de RDS). S3 Lifecycle (`STANDARD_IA` / `GLACIER_IR`), ECR Lifecycle (5 imágenes) y retención CW 14 días controlan el crecimiento. |
| **Mayor disponibilidad (Producción Multi-AZ)** | `MinServiceCapacity=2` en Fargate (8 tareas en 2 AZ, ~$70.80), RDS `MultiAZ: true` (~$25–$30), ALB + CloudFront + NAT Gateway (opcional si ECS pasa a privadas, +$32.40). | **~$115 – $155 USD/mes** según uso de NAT Gateway; eleva disponibilidad al eliminar los SPOF de tarea única y base Single-AZ. |

Para cada partida usar cantidad × precio por unidad de la región y fecha elegidas. Sumar, registrar moneda y dividir por equipos procesados si se conoce ese volumen. Separar créditos del costo bruto. La evidencia histórica EC2/PM2 (`$0.00/mes` en capa gratuita) explica únicamente la etapa previa monolítica; el detalle completo y la tabla de SPOFs constan en [la arquitectura final híbrida](../arquitectura_cloud_parte3/01_ARQUITECTURA_FINAL_HIBRIDA_AWS.md).
