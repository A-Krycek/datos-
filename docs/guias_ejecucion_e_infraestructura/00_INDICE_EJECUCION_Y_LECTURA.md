# ÍNDICE MAESTRO DE LECTURA Y EJECUCIÓN SECCIONADA — ECORAEE CLOUD

Esta carpeta organiza de forma **seccionada y paso a paso** toda la documentación operativa para entender, levantar en local, desplegar en AWS y ejecutar pruebas sobre **EcoRAEE Cloud**.

Para la estructura actual con la carpeta produccion, consulta la [guía AWS por estudiante](04_GUIA_AWS_POR_ESTUDIANTE.md). Incluye el orden de publicación y los accesos pendientes para Ihair, Matias y Daniel. Las guías anteriores describen también las etapas históricas del proyecto.

---

## Orden Recomendado de Lectura y Ejecución

| Sección | Archivo | Qué aprenderás / Qué ejecutarás | Cuándo usarlo |
| :---: | :--- | :--- | :--- |
| **Sección 1** | [`01_COMO_LEVANTAR_PROYECTO_EN_LOCAL_PASO_A_PASO.md`](01_COMO_LEVANTAR_PROYECTO_EN_LOCAL_PASO_A_PASO.md) | Cómo instalar dependencias, crear usuarios demo (`seed_dev.py`), arrancar FastAPI + Frontend Vanilla (`/app`), correr el algoritmo Edmonds-Karp y validar `pytest` / `ruff`. | Cuando quieras correr o demostrar el sistema completo en tu laptop sin depender de AWS. |
| **Sección 2** | [`02_COMO_LEVANTAR_INFRAESTRUCTURA_AWS_DESDE_CERO.md`](02_COMO_LEVANTAR_INFRAESTRUCTURA_AWS_DESDE_CERO.md) | Cómo desplegar la VPC, RDS PostgreSQL, Bucket S3 privado e IAM Role vía CloudFormation, configurar EC2 + PM2 + Nginx HTTPS y publicar el frontend en S3. | Cuando quieras levantar o auditar la infraestructura base en Amazon Web Services (\$0.00 Free Tier). |
| **Sección 3** | [`03_COMO_EJECUTAR_BASE_DE_DATOS_SQL_SERVER_Y_PRUEBAS.md`](03_COMO_EJECUTAR_BASE_DE_DATOS_SQL_SERVER_Y_PRUEBAS.md) | Orden exacto de ejecución de los scripts `01_DDL.sql` a `08_transacciones.sql` en SQL Server (SSMS), vistas, triggers, pruebas ACID y correspondencia con las tablas MVP. | Para revisar o exponer las entregas académicas de Sistemas de Gestión de Bases de Datos (Fases 2 y 3). |
| **Sección 4** | [`02_GUIA_DESPLIEGUE_Y_DEMO_VIDEO.md`](../arquitectura_cloud_parte3/02_GUIA_DESPLIEGUE_Y_DEMO_VIDEO.md) | Cómo ejecutar `docker compose`, desplegar los 4 microservicios (ECR/ECS Fargate) + 3 Lambdas (SAM/API Gateway/SQS/DynamoDB) en AWS y grabar el video de 10 minutos (**Parte III**). | Para levantar, probar y grabar la evolución final en microservicios/serverless en AWS. |

---

## Archivos Renombrados de Infraestructura AWS (`infrastructure/aws_cloud/`)

Para facilitar la lectura por orden numérico de ejecución, los artefactos en `infrastructure/aws_cloud/` quedaron organizados así:

1. [`01_ARQUITECTURA_AWS_COSTO_CERO_BLUEPRINT.md`](../../infrastructure/aws_cloud/01_ARQUITECTURA_AWS_COSTO_CERO_BLUEPRINT.md) — Diseño de red, costos (\$0.00/mes) y Security Groups encadenados.
2. [`02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml`](../../infrastructure/aws_cloud/02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml) — Plantilla YAML reproducible de Infraestructura como Código (IaC).
3. [`03_REPORTE_EJECUCION_BACKEND_EC2_CON_PM2.md`](../../infrastructure/aws_cloud/03_REPORTE_EJECUCION_BACKEND_EC2_CON_PM2.md) — Reporte real de operación en instancia EC2 Ubuntu administrada con PM2.
4. [`04_CONFIGURACION_REVERSE_PROXY_NGINX_HTTPS.conf`](../../infrastructure/aws_cloud/04_CONFIGURACION_REVERSE_PROXY_NGINX_HTTPS.conf) — Plantilla Nginx para exponer HTTPS (puerto 443) manteniendo el puerto 8000 cerrado al público.
