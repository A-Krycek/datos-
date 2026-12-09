# Guía de Despliegue, Validación Final y Guion de Video (Parte III)

## 1. Validación Local Previa al Despliegue en AWS

### 1.1 Suite de Pruebas Automatizadas y Linter
```powershell
python -m pytest backend/tests microservices/tests serverless/tests -v
ruff check backend microservices serverless
```

### 1.2 Ejecución Completa en Contenedores Locales (`docker compose`)
```powershell
copy .env.microservices.example .env
docker compose up --build -d
.\infrastructure\aws_cloud\scripts\test_microservices_endpoints.ps1 -Password "<PASSWORD_DEV>"
```
* **Frontend SPA:** `http://localhost:8080/app/`
* **Gateway Health:** `http://localhost:8080/health`
* **Swagger por microservicio:**
  * `http://localhost:8080/api/v1/auth/docs`
  * `http://localhost:8080/api/v1/devices/docs`
  * `http://localhost:8080/api/v1/evidences/docs`
  * `http://localhost:8080/api/v1/network/docs`

---

## 2. Despliegue en AWS (Microservicios ECR/ECS Fargate + Serverless SAM)

### Prerrequisitos
* AWS CLI v2 configurado (`aws configure`) con permisos para CloudFormation, ECR, ECS, RDS, S3, Lambda, API Gateway, SQS, SNS, DynamoDB, Secrets Manager, IAM y CloudWatch.
* AWS SAM CLI instalado y Docker Desktop activo.

### Despliegue Automático (PowerShell / Bash)
```powershell
.\infrastructure\aws_cloud\scripts\deploy_aws_parte3.ps1 -EnvironmentName dev -AwsRegion us-east-1
```
El script ejecuta en orden:
1. Crea VPC, subredes públicas/privadas, Security Groups, repositorios **Amazon ECR**, **RDS PostgreSQL**, **S3**, **ALB**, **Secrets Manager**, **IAM Roles** y **CloudWatch Dashboard** (`04_cloudformation_microservices_ecs.yaml`).
2. Compila y despliega el stack Serverless (`serverless/template.yaml`) con **API Gateway**, **3 Lambdas**, **SQS/DLQ**, **SNS** y **DynamoDB**.
3. Construye las 4 imágenes Docker (`auth-service`, `devices-service`, `evidences-service`, `network-service`) y las sube a **Amazon ECR**.
4. Activa los 4 **ECS Services en AWS Fargate** inyectando `SQS_QUEUE_URL` y `CORS_ORIGINS`.
5. Actualiza `frontend/vanilla/config.js` con las URLs del ALB y API Gateway y sincroniza el frontend hacia **Amazon S3**.

### Limpieza de Recursos (Control de Costos tras Pruebas y Grabación)
```powershell
.\infrastructure\aws_cloud\scripts\teardown_aws_parte3.ps1 -EnvironmentName dev -AwsRegion us-east-1
```

---

## 3. Guion del Video de Demostración (Máximo 10 Minutos — 3 Integrantes)

> **Regla de entrega:** Máximo **10 minutos totales**; participan los 3 integrantes mostrando ejecución real (no solo diapositivas).

| Tiempo | Responsable | Sección Obligatoria | Qué mostrar en pantalla |
| :---: | :--- | :--- | :--- |
| **0:00 – 1:15** | **Integrante 1 (Daniel Pazmiño)** | **Introducción y Arquitectura Final** | Mostrar el diagrama en **Lucidchart** con íconos oficiales AWS explicando la evolución Parte II → Parte III (VPC, ALB, 4 microservicios ECS Fargate, RDS privado, S3, SQS/SNS, DynamoDB, 3 Lambdas y API Gateway). |
| **1:15 – 3:45** | **Integrante 1 (Daniel Pazmiño)** | **Aplicación Web Funcional + Microservicios Auth & Devices** | Abrir la URL pública del Frontend en S3. Iniciar sesión RBAC (`auth-service`). Registrar un dispositivo RAEE nuevo y mostrar la tabla de inventario, cambio de estado y trazabilidad (`devices-service` + RDS). |
| **3:45 – 6:00** | **Integrante 2 (Matias Herrera)** | **Microservicios Evidences & Network + Integración Inter-Servicios** | Subir una foto de evidencia al dispositivo (`evidences-service` → S3 con Presigned URL). Ejecutar `/api/v1/devices/{qr}/full-dossier` mostrando cómo `devices-service` consulta en vivo a `evidences-service` y `network-service`. Mostrar la optimización Edmonds-Karp (`3,100 kg` Base vs `2,000 kg` Contingencia). |
| **6:00 – 8:15** | **Integrante 3 (Ihair Llamuca)** | **Capa Serverless (Lambda, SQS, DynamoDB, API Gateway)** | Mostrar en consola AWS la cola **SQS**, las 3 funciones **AWS Lambda** (`TraceabilityAudit`, `ComplianceCertificate`, `EvidenceValidator`), el ítem creado automáticamente en **DynamoDB** tras el registro en el Frontend, y llamar al endpoint `/api/v1/serverless/compliance-report/{qr}` en API Gateway. |
| **8:15 – 9:30** | **Todos (rotación breve)** | **Seguridad IAM, CloudWatch y Aporte Individual** | Mostrar los roles IAM de mínimo privilegio, Secrets Manager, logs JSON en **CloudWatch Logs Insights** y el Dashboard/Alarmas. Cada integrante resume en 20 segundos su aporte específico al desarrollo, arquitectura y despliegue. |
| **9:30 – 10:00** | **Cierre** | **Conclusión y Control de Costos** | Confirmar cumplimiento de trazabilidad extremo a extremo y mencionar la ejecución del script de limpieza/teardown para mantener costos controlados. |
