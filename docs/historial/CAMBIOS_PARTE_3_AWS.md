# Registro de Cambios — Sincronización GitHub y Actividad Final Parte III (EcoRAEE Cloud en AWS)

**Fecha:** 2026-12-09  
**Ramas publicadas:**
- `pr/parte-3-aws` en el fork `sethbis/datos-` (basada directamente en `A-Krycek/datos-` `main` @ `445a625`) para Pull Request hacia `A-Krycek/datos-` (`main`).
- `feat/parte-3-aws` en `sethbis/ecoraee-cloud`.  
**Arquitectura Implementada:** **Híbrida** — Microservicios Contenerizados (Docker + Amazon ECR + Amazon ECS Fargate + ALB) + Capa Serverless Event-Driven (AWS Lambda + Amazon API Gateway + Amazon SQS/DLQ + Amazon SNS + Amazon DynamoDB + Amazon S3).

---

## 1. Sincronización con GitHub

1. **Diagnóstico inicial:** El worktree local se encontraba en el commit `701c0a3` (estructura antigua del 23 de noviembre de 2026), desfasado frente a `upstream` (`A-Krycek/datos-`), cuya rama `main` (`445a625`, 3 de diciembre de 2026) contiene la reestructuración internacional (`backend/`, `frontend/`, `infrastructure/`, `database/`, `docs/`, `.github/workflows/ci.yml`), el endurecimiento de seguridad (bcrypt, `CORS_ORIGINS`, eliminación de credenciales quemadas) y `pytest` + `ruff`.
2. **Acción ejecutada:**
   - `git fetch upstream` y `git fetch origin`
   - `git checkout -b feat/parte-3-aws upstream/main`
   - Base verificada en `445a625` (`feat: harden security and local deployment`) antes de construir la evolución de la Parte III.

---

## 2. Resumen de Archivos Creados y Modificados

### 2.1 Capa Compartida y Microservicios (`microservices/`)

| Archivo | Propósito / Cambio |
| :--- | :--- |
| `microservices/__init__.py` | Paquete raíz de microservicios. |
| `microservices/shared/__init__.py` | Paquete de utilidades compartidas. |
| `microservices/shared/config.py` | `ServiceSettings` con validación estricta en `ENVIRONMENT=production` (`SECRET_KEY >= 32`, PostgreSQL RDS, `CORS_ORIGINS`), URLs inter-servicios y configuración S3/SQS. |
| `microservices/shared/observability.py` | Logger JSON compatible con **Amazon CloudWatch Logs Insights** y middleware `RequestObservabilityMiddleware` (`X-Request-ID`, `X-Service-Name`, latencia `duration_ms`). |
| `microservices/shared/database.py` | Adaptador dual nativo SQLite / PostgreSQL (`psycopg2`), DDL idempotente (incluye tabla `auditoria_eventos`) y `check_db_health()`. |
| `microservices/shared/security.py` | Autenticación JWT HS256, hash bcrypt (`passlib`), `RoleChecker` (RBAC mínimo privilegio) y `build_forward_headers()` para propagación de identidad entre microservicios. |
| `microservices/shared/events.py` | `EventPublisher` para emisión de eventos JSON (`DEVICE_REGISTERED`, `STATE_CHANGED`, `EVALUATION_RECORDED`, `FINAL_DESTINATION_RECORDED`, `EVIDENCE_UPLOADED`, `DEVICE_DEACTIVATED`) hacia **Amazon SQS** con respaldo local en `auditoria_eventos`. |
| `microservices/shared/schemas.py` | DTOs Pydantic v2 compartidos (sin `Config` deprecados). |
| `microservices/auth-service/app/main.py` (+ `Dockerfile`, `requirements.txt`) | **Microservicio 1 (`:8001`):** Login OAuth2/JWT, `/me`, `/verify` (introspección), `/users` (admin) y `/health`. |
| `microservices/devices-service/app/main.py` (+ `Dockerfile`, `requirements.txt`) | **Microservicio 2 (`:8002`):** CRUD dispositivos, lotes, centros, evaluaciones RN-04, destino final RN-08, transiciones atómicas, métricas y endpoint `GET /api/v1/devices/{identifier}/full-dossier` que orquesta llamadas HTTP reales hacia `evidences-service` y `network-service`. |
| `microservices/evidences-service/app/main.py` (+ `Dockerfile`, `requirements.txt`) | **Microservicio 3 (`:8003`):** Validación estricta de archivos (MIME, extensión, SHA-256, `<= 5 MB`), validación cruzada con `devices-service`, subida a **Amazon S3** (y modo `STORAGE_MODE=local` para dev/tests), generación de **Presigned URLs** y publicación SQS. |
| `microservices/network-service/app/main.py` + `edmonds_karp.py` (+ `Dockerfile`, `requirements.txt`) | **Microservicio 4 (`:8004`):** Motor matemático **Edmonds-Karp** (`/optimize-flow` y `/capacity-summary`). Corrige el manejo de filas SQL en consultas dinámicas de `arista_red`. |
| `microservices/gateway/nginx.conf` + `Dockerfile` | API Gateway Nginx (`:8080`) que replica el enrutamiento por prefijo del ALB (`/api/v1/auth`, `/api/v1/devices`, `/api/v1/evidences`, `/api/v1/network`) y sirve el frontend SPA en `/app/`. |
| `docker-compose.yml` + `.env.microservices.example` | Orquestación local completa (`postgres:16-alpine` + 4 microservicios + `gateway`) con healthchecks y sin secretos quemados. |

### 2.2 Capa Serverless (`serverless/`)

| Archivo | Propósito / Cambio |
| :--- | :--- |
| `serverless/template.yaml` | Plantilla **AWS SAM / CloudFormation** con `EcoRAEEHttpApi` (API Gateway HTTP API + Access Logs + throttling), `RAEEEventsQueue` + `RAEEEventsDLQ` (SQS), `EcoRAEEAlertsTopic` (SNS), `AuditEventsTable` (DynamoDB `PAY_PER_REQUEST`), 3 Lambdas con IAM de mínimo privilegio y alarmas CloudWatch. |
| `serverless/functions/traceability_audit/handler.py` | **Lambda 1:** Trigger SQS (`ReportBatchItemFailures`) + `GET /api/v1/serverless/traceability-audit/{codigo_qr}`. Persiste eventos en DynamoDB y dispara alertas SNS para eventos críticos. |
| `serverless/functions/compliance_certificate/handler.py` | **Lambda 2:** `GET /api/v1/serverless/compliance-report/{codigo_qr}`. Consolida eventos de DynamoDB y evidencias en S3; permite archivado JSON en S3 (`?archive=true`) con Presigned URL. |
| `serverless/functions/evidence_validator/handler.py` | **Lambda 3:** Trigger `s3:ObjectCreated:*` sobre `evidencias/*`. Verifica extensión, tamaño `<= 5 MB` y metadata `sha256`; audita en DynamoDB y alerta por SNS si hay rechazo. |
| `serverless/requirements.txt` + `serverless/README.md` | Dependencias y guía rápida de despliegue SAM. |

### 2.3 Infraestructura AWS (`infrastructure/aws_cloud/`)

| Archivo | Propósito / Cambio |
| :--- | :--- |
| `infrastructure/aws_cloud/04_cloudformation_microservices_ecs.yaml` | Plantilla CloudFormation completa: VPC, subredes públicas/privadas, IGW, Security Groups en cadena, 4 repositorios **ECR** (`ScanOnPush`), **ECS Cluster** con Container Insights, **AWS Cloud Map** (`ecoraee.local`), **ALB** con 4 Target Groups y Listener Rules, **Secrets Manager** (`DBMasterSecret`, `JWTSecret`), **RDS PostgreSQL 16.3**, **S3** evidencias y frontend, roles **IAM por servicio** (mínimo privilegio), **CloudWatch Log Groups**, Dashboard y Alarmas. |
| `infrastructure/aws_cloud/ecs/*.json` | 4 Task Definitions JSON de referencia (`auth-service`, `devices-service`, `evidences-service`, `network-service`). |
| `infrastructure/aws_cloud/scripts/deploy_aws_parte3.ps1` y `.sh` | Automatización completa de despliegue híbrido (CloudFormation base -> SAM Serverless -> Docker build/push ECR -> ECS Services -> Frontend S3). |
| `infrastructure/aws_cloud/scripts/teardown_aws_parte3.ps1` y `.sh` | Script de limpieza controlada para eliminar stacks y evitar cobros innecesarios en AWS tras las pruebas y grabación. |
| `infrastructure/aws_cloud/scripts/test_microservices_endpoints.ps1` | Script de verificación end-to-end contra Gateway local (`:8080`) o ALB de AWS. |
| `infrastructure/aws_cloud/01_ARQUITECTURA_AWS_COSTO_CERO_BLUEPRINT.md` *(antes `01_cloud_architecture_blueprint.md`)* | Actualizado con sección 4 enlazando la evolución arquitectónica de Parte III. |

### 2.4 Frontend SPA (`frontend/vanilla/`)

| Archivo | Propósito / Cambio |
| :--- | :--- |
| `frontend/vanilla/config.js` | Añade `serverlessBaseUrl` y `architectureMode: "hybrid-microservices-serverless"`. |
| `frontend/vanilla/app.js` | Reconoce puerto `:8080` del Gateway Nginx, agrega `ApiService.getFullDossier()`, `ApiService.getServerlessComplianceReport()` y `renderHybridCloudStatus()` en la vista de trazabilidad sin romper compatibilidad con el monolito ni el modo local. |

### 2.5 Pruebas, CI y Documentación

| Archivo | Propósito / Cambio |
| :--- | :--- |
| `microservices/tests/test_microservices_integration.py` | 4 pruebas de integración cubriendo `/health`, headers CloudWatch, `/auth/verify` + RBAC 403, CRUD + eventos SQS, Edmonds-Karp (`3100.0` / `2000.0`), subida de evidencias y comunicación inter-servicios en `/full-dossier`. |
| `serverless/tests/test_serverless_handlers.py` | 3 pruebas unitarias cubriendo `traceability_audit` (SQS partial batch + DynamoDB + SNS + GET), `compliance_certificate` (DynamoDB + S3 + archive + 404) y `evidence_validator` (S3 trigger válido y rechazado). |
| `infrastructure/ci/ecoraee_ci.yml` | Plantilla actualizada de GitHub Actions (`ruff check backend microservices serverless` y `pytest backend/tests microservices/tests serverless/tests -q`), almacenada fuera de `.github/workflows/` porque el token OAuth local no posee scope `workflow`. |
| `docs/arquitectura_cloud_parte3/01_ARQUITECTURA_FINAL_HIBRIDA_AWS.md` | Diseño final completo (Partes 1 y 4), diagramas Mermaid, matriz IAM/CloudWatch y guía exacta para el diagrama en **Lucidchart** con íconos oficiales AWS. |
| `docs/arquitectura_cloud_parte3/02_GUIA_DESPLIEGUE_Y_DEMO_VIDEO.md` | Guía de validación local/AWS (Parte 5), limpieza de costos y guion cronometrado de 10 minutos para los 3 integrantes. |

> **Nota para GitHub Actions:** Para activar el pipeline completo en GitHub Actions, autentica con scope `workflow` (`gh auth refresh -s workflow`) o copia `infrastructure/ci/ecoraee_ci.yml` a `.github/workflows/ci.yml` desde la interfaz web de GitHub.

---

## 3. Verificaciones Ejecutadas

| Verificación | Comando | Resultado Observado |
| :--- | :--- | :--- |
| **Pruebas Backend + Microservicios + Serverless** | `python -m pytest backend/tests microservices/tests serverless/tests -v` | **13/13 PASSED** (6 de `backend`, 4 de `microservices`, 3 de `serverless`). |
| **Linter Ruff** | `ruff check backend microservices serverless` | **All checks passed!** (0 errores). |
| **Validación YAML / CloudFormation / SAM** | PyYAML con constructor de etiquetas `!Ref`/`!Sub`/`!GetAtt`/`!Select`/`!GetAZs` | **3/3 YAML válidos** (`04_cloudformation_microservices_ecs.yaml`, `serverless/template.yaml`, `docker-compose.yml`). |
| **Validación JSON Task Definitions** | `json.loads` sobre `infrastructure/aws_cloud/ecs/*.json` | **4/4 JSON válidos**. |
| **Validación Docker Compose** | `docker compose config --quiet` | **Exit code 0**. |

---

## 4. Pasos Pendientes en Cuenta AWS (Requiere Credenciales AWS del Equipo)

En esta computadora no se encontraba instalado AWS CLI ni configuradas credenciales `~/.aws`, por lo que los recursos aún deben desplegarse desde la máquina con acceso a la cuenta AWS del equipo:

1. Ejecutar `.\infrastructure\aws_cloud\scripts\deploy_aws_parte3.ps1 -EnvironmentName dev -AwsRegion us-east-1`.
2. Construir el diagrama final en **Lucidchart** usando los íconos oficiales AWS siguiendo la guía en `docs/arquitectura_cloud_parte3/01_ARQUITECTURA_FINAL_HIBRIDA_AWS.md`.
3. Realizar la grabación del video (máx. 10 min) siguiendo `docs/arquitectura_cloud_parte3/02_GUIA_DESPLIEGUE_Y_DEMO_VIDEO.md`.
4. Al terminar las pruebas y grabación, ejecutar `.\infrastructure\aws_cloud\scripts\teardown_aws_parte3.ps1` para evitar costos innecesarios.
5. Revisar y aprobar el Pull Request abierto desde `sethbis/datos-` (`pr/parte-3-aws`) hacia `A-Krycek/datos-` (`main`).
