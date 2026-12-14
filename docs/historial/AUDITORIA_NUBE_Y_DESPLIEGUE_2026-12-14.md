# EcoRAEE Cloud · Auditoría de Rúbrica y Despliegue AWS

14 de diciembre de 2026 · Base: `upstream/main` (`08bcea2`) + [PR #23](https://github.com/A-Krycek/datos-/pull/23) (`a6c5dca`) · Entorno: `dev` (`us-east-1`, cuenta `1885****0842`)

Tras auditar la solución vigente frente a las instrucciones y la rúbrica final de **EcoRAEE Cloud — Arquitectura Integral en AWS**, se aplicaron mejoras de almacenamiento, respaldos, monitorización, IAM y documentación en el repositorio y se desplegaron y verificaron en vivo sobre los stacks activos de AWS.

## 1. Resumen de cambios aplicados para la rúbrica final

| Parte / Criterio | Cambio realizado | Artefactos modificados |
|---|---|---|
| **Parte 1** (Arquitectura e infraestructura) | Se generaron diagramas vectoriales y fuentes Mermaid actualizados de la arquitectura híbrida integral y de la matriz IAM. | [diagrama_arquitectura_final_aws.svg](../arquitectura_cloud_parte3/diagrama_arquitectura_final_aws.svg), [diagrama_arquitectura_final_aws.mmd](../arquitectura_cloud_parte3/diagrama_arquitectura_final_aws.mmd), [diagrama_iam_roles_politicas.svg](../arquitectura_cloud_parte3/diagrama_iam_roles_politicas.svg), [diagrama_iam_roles_politicas.mmd](../arquitectura_cloud_parte3/diagrama_iam_roles_politicas.mmd) |
| **Parte 2** (Almacenamiento y bases de datos) | Se agregó `LifecycleConfiguration` (`EvidenciasTieringAndCleanup`) en `EvidenciasS3Bucket` (`30d` → `STANDARD_IA`, `90d` → `GLACIER_IR`, `90d` expiración de versiones no actuales, `7d` aborto de multipartes) y **Point-in-Time Recovery (PITR)** en `AuditEventsTable` (DynamoDB). Se documentó la justificación de no activar CRR en laboratorio. | [04_cloudformation_microservices_ecs.yaml](../../produccion/infrastructure/aws/cloudformation/04_cloudformation_microservices_ecs.yaml), [template.yaml](../../produccion/serverless/template.yaml), [01_ARQUITECTURA_FINAL_HIBRIDA_AWS.md](../arquitectura_cloud_parte3/01_ARQUITECTURA_FINAL_HIBRIDA_AWS.md) |
| **Parte 3** (Seguridad, IAM y políticas) | Se actualizó la plantilla de roles del equipo para crear **Customer Managed Policies** (`EcoRAEE-*-Policy-dev`), adjuntar la **AWS Managed Policy** `CloudWatchReadOnlyAccess` y nombrar los roles por integrante (`EcoRAEE-Frontend-Daniel-dev`, `EcoRAEE-Backend-Ihair-dev`, `EcoRAEE-Data-Matias-dev`), **sin crear usuarios ni grupos IAM nuevos** para respetar las identidades previas de la cuenta. | [05_roles_equipo.yaml](../../produccion/infrastructure/aws/cloudformation/05_roles_equipo.yaml), [04_GUIA_AWS_POR_ESTUDIANTE.md](../guias_ejecucion_e_infraestructura/04_GUIA_AWS_POR_ESTUDIANTE.md) |
| **Parte 4** (Disponibilidad, elasticidad y monitorización) | Se conectaron las 4 alarmas CloudWatch (`ALB5XXAlarm`, `RDSCpuAlarm`, `DLQMessagesAlarm`, `TraceabilityLambdaErrorsAlarm`) hacia `EcoRAEEAlertsTopic` (SNS) mediante `AlarmActions`, se añadieron 2 widgets de CPU y Memoria ECS Fargate en `EcoRAEECloudWatchDashboard` y se incorporó la tabla formal de SPOFs y RTO/RPO. | [04_cloudformation_microservices_ecs.yaml](../../produccion/infrastructure/aws/cloudformation/04_cloudformation_microservices_ecs.yaml), [template.yaml](../../produccion/serverless/template.yaml), [deploy_aws_parte3.ps1](../../produccion/infrastructure/aws/scripts/deploy_aws_parte3.ps1), [deploy_aws_parte3.sh](../../produccion/infrastructure/aws/scripts/deploy_aws_parte3.sh) |
| **Parte 5** (Optimización de rendimiento y costos) | Se reemplazó la referencia ambigua al costo `$0.00/mes` de la etapa EC2 anterior por un presupuesto real por escenarios (laboratorio ~20 h/mes con `teardown` vs. producción 24/7 vs. Multi-AZ), estrategia de caché (CloudFront + oportunidades futuras) y S3 Lifecycle. | [01_ARQUITECTURA_FINAL_HIBRIDA_AWS.md](../arquitectura_cloud_parte3/01_ARQUITECTURA_FINAL_HIBRIDA_AWS.md), [06_Nube_costos_y_disponibilidad.md](../notebooklm/06_Nube_costos_y_disponibilidad.md), [04_ARQUITECTURA_EN_LA_NUBE_AWS.md](../documentacion_por_materia/04_ARQUITECTURA_EN_LA_NUBE_AWS.md) |

## 2. Evidencias de despliegue y verificación en vivo en AWS (`2026-12-14`)

Los tres stacks en `us-east-1` se actualizaron a **`UPDATE_COMPLETE`** mediante ChangeSets inspeccionados previamente (`Replacement: False` en RDS, S3, VPC, ALB, CloudFront y servicios ECS):

1. **`ecoraee-serverless-parte3` (`UPDATE_COMPLETE`):**
   - **DynamoDB PITR (`ecoraee-audit-events-dev`):** `PointInTimeRecoveryStatus: ENABLED`, `RecoveryPeriodInDays: 35`.
   - **Alarmas conectadas a SNS (`ecoraee-alerts-dev`):** `ecoraee-dlq-not-empty-dev` y `ecoraee-lambda-audit-errors-dev` en estado `OK`.
2. **`ecoraee-ecs-parte3` (`UPDATE_COMPLETE`, `ImageTag=release-20261213222500-10684`):**
   - **S3 Lifecycle (`ecoraee-evidencias-storage-dev-1885****0842`):** regla `EvidenciasTieringAndCleanup` con `Status: Enabled` sobre `Prefix: evidencias/` (`30d -> STANDARD_IA`, `90d -> GLACIER_IR`, `NoncurrentDays: 90`, `AbortIncompleteMultipartUpload: 7`).
   - **Alarmas conectadas a SNS (`ecoraee-alerts-dev`):** `ecoraee-alb-5xx-dev` y `ecoraee-rds-high-cpu-dev` en estado `OK`.
   - **CloudWatch Dashboard (`EcoRAEE-Cloud-Parte3-dev`):** 4 widgets activos (`ALB Requests & HTTP 5XX`, `RDS PostgreSQL CPU & Connections`, `ECS Fargate CPU Utilization (%)`, `ECS Fargate Memory Utilization (%)`).
3. **`ecoraee-roles-equipo` (`UPDATE_COMPLETE`):**
   - Roles creados con identificador de integrante: `EcoRAEE-Frontend-Daniel-dev`, `EcoRAEE-Backend-Ihair-dev` y `EcoRAEE-Data-Matias-dev`.
   - Customer Managed Policies creadas: `EcoRAEE-Frontend-Daniel-Policy-dev`, `EcoRAEE-Backend-Ihair-Policy-dev` y `EcoRAEE-Data-Matias-Policy-dev`, más AWS Managed Policy `CloudWatchReadOnlyAccess` en el rol de Ihair.
   - Se mantuvieron intactos los 6 usuarios y 6 grupos IAM previos de la cuenta.
4. **Verificaciones operativas en vivo:**
   - **CloudFront (`https://d1h1oapukkaurm.cloudfront.net`):** `/api/v1/auth/health`, `/api/v1/devices/health`, `/api/v1/evidences/health` y `/api/v1/network/health` respondieron `"status":"healthy"` y `"database":"connected"`. En el bucket del frontend figuran publicados `qr.js` y `vendor/qr-codec.min.js`.
   - **SQS / DLQ / DynamoDB:** `0` mensajes pendientes en `ecoraee-events-queue-dev` y `0` en `ecoraee-events-dlq-dev`; `37` ítems registrados en `ecoraee-audit-events-dev`, incluyendo `FINAL_DESTINATION_RECORDED` en `QR-UIDA-PC-001`, `QR-UIDA-PC-009`, `QR-UIDA-MO-004` y `QR-UIDA-SW-003`.
   - **AWS CloudTrail:** `LookupEvents` activo registrando operaciones recientes (`GetBucketLifecycle`, `AssumeRole`, `GetInstancesHealthStatus`).

## 3. Pendientes opcionales y acciones para la defensa en vivo

- **Alertas por correo (opcionales, pospuestas por el equipo):** suscripción `AlertEmail` en el tópico SNS `ecoraee-alerts-dev` y configuración de presupuesto en **AWS Budgets**.
- **Demostración en vivo ante el jurado:** recorrido funcional completo en `https://d1h1oapukkaurm.cloudfront.net`, prueba positiva y negativa (`AccessDenied`) con los roles IAM de `ecoraee-roles-equipo`, inspección en vivo de **CloudTrail → Event history** y ejecución de `teardown_aws_parte3` al concluir la evaluación para controlar costos.
