# Arquitectura Final Híbrida de EcoRAEE Cloud en AWS — Parte III

**Institución:** Universidad Internacional del Ecuador (UIDE) / Arizona State University (ASU)  
**Proyecto Integrador — Quinto Semestre**  
**Evolución:** De aplicación monolítica (EC2 + RDS + S3) hacia **Arquitectura Híbrida (Microservicios en ECS Fargate + Capa Serverless en AWS Lambda / API Gateway / SQS / SNS / DynamoDB)**.

---

## 1. Evolución Arquitectónica (Parte II → Parte III)

En la Parte II, EcoRAEE Cloud operaba como una API FastAPI monolítica ejecutándose con PM2 sobre una única instancia Amazon EC2 (`t3.micro`). Aunque funcional, presentaba acoplamiento entre módulos (autenticación, catálogo RAEE, evidencias S3 y motor matemático Edmonds-Karp) y escalamiento conjunto obligatorio.

En la **Parte III**, la plataforma evoluciona hacia una **arquitectura híbrida modular** que combina:
1. **Alternativa A (Microservicios Contenerizados):** Cuatro servicios FastAPI independientes empaquetados con Docker, publicados en **Amazon ECR**, ejecutados en **Amazon ECS con AWS Fargate**, expuestos mediante un **Application Load Balancer (ALB)** con enrutamiento por prefijo de ruta y descubrimiento interno vía **AWS Cloud Map (`ecoraee.local`)**.
2. **Alternativa B (Capa Serverless Event-Driven):** Tres funciones **AWS Lambda** (Python 3.12) orquestadas con **Amazon API Gateway (HTTP API)**, **Amazon SQS (+ Dead Letter Queue)**, **Amazon SNS**, **Amazon DynamoDB** y triggers sobre **Amazon S3**, garantizando auditoría inmutable, validación asíncrona de evidencias y generación de reportes de cumplimiento sin administrar servidores.

---

## 2. Diagrama de Arquitectura Final (Referencia para Lucidchart)

```mermaid
flowchart TB
    User["Usuarios / Operadores / Auditores"]

    subgraph Edge["Capa de Presentacion y Entrada"]
        S3Web["Amazon S3 Static Website<br/>Frontend SPA Vanilla"]
        ALB["Application Load Balancer<br/>(Enrutamiento por Ruta HTTP/HTTPS)"]
        APIGW["Amazon API Gateway HTTP API<br/>(Endpoints Serverless)"]
    end

    subgraph VPC["Amazon VPC (10.0.0.0/16)"]
        subgraph Public["Subredes Publicas (10.0.1.0/24, 10.0.2.0/24)"]
            Auth["ECS Fargate: auth-service :8001<br/>JWT + RBAC"]
            Devices["ECS Fargate: devices-service :8002<br/>Dispositivos, Lotes, Trazabilidad"]
            Evidences["ECS Fargate: evidences-service :8003<br/>Carga y Presigned URLs"]
            Network["ECS Fargate: network-service :8004<br/>Edmonds-Karp Max-Flow"]
        end
        subgraph Private["Subredes Privadas (10.0.11.0/24, 10.0.12.0/24)"]
            RDS[("Amazon RDS PostgreSQL 16<br/>db.t3.micro (Aislada)")]
        end
    end

    subgraph Serverless["Capa Serverless y Mensajeria"]
        SQS["Amazon SQS + DLQ<br/>ecoraee-events-queue"]
        LambdaAudit["AWS Lambda<br/>TraceabilityAuditFunction"]
        LambdaCert["AWS Lambda<br/>ComplianceCertificateFunction"]
        LambdaVal["AWS Lambda<br/>EvidenceValidatorFunction"]
        DDB[("Amazon DynamoDB<br/>ecoraee-audit-events")]
        SNS["Amazon SNS<br/>ecoraee-alerts"]
    end

    subgraph SecurityObs["Almacenamiento, Seguridad y Monitoreo"]
        S3Evid["Amazon S3 Privado<br/>ecoraee-evidencias-storage"]
        ECR["Amazon ECR<br/>4 Repositorios + ScanOnPush"]
        Secrets["AWS Secrets Manager<br/>DB & JWT Secrets"]
        CW["Amazon CloudWatch<br/>Logs JSON + Dashboard + Alarmas"]
        IAM["AWS IAM<br/>Roles por Servicio (Minimo Privilegio)"]
    end

    User --> S3Web
    S3Web --> ALB
    S3Web --> APIGW

    ALB -->|/api/v1/auth*| Auth
    ALB -->|/api/v1/devices*| Devices
    ALB -->|/api/v1/evidences*| Evidences
    ALB -->|/api/v1/network*| Network

    Devices <-->|HTTP Interno ecoraee.local| Evidences
    Devices <-->|HTTP Interno ecoraee.local| Network
    Evidences -->|Valida QR| Devices

    Auth & Devices & Evidences & Network -->|Puerto 5432| RDS
    Evidences -->|Put/Get/Delete + Presigned URL| S3Evid
    Devices & Evidences -->|Eventos JSON| SQS

    SQS --> LambdaAudit
    S3Evid -->|ObjectCreated| LambdaVal
    APIGW -->|/api/v1/serverless/traceability-audit| LambdaAudit
    APIGW -->|/api/v1/serverless/compliance-report| LambdaCert

    LambdaAudit & LambdaVal --> DDB
    LambdaCert -->|Consulta| DDB
    LambdaCert -->|Lista / Archiva| S3Evid
    LambdaAudit & LambdaVal -->|Alertas Criticas| SNS

    ECR -.->|Pull Imagenes| Public
    Secrets -.->|Inyeccion Segura| Public
    Public & Serverless --> CW
    IAM -.-> Public & Serverless
```

---

## 3. Catálogo de Componentes y Responsabilidades

### 3.1 Microservicios en Amazon ECS Fargate

| Microservicio | Puerto | Rutas Expuestas | Responsabilidad Específica | Comunicación |
| :--- | :---: | :--- | :--- | :--- |
| **`auth-service`** | `8001` | `/api/v1/auth/*` | Autenticación OAuth2/JWT, bcrypt, RBAC, introspección (`/verify`) y administración de usuarios. | Lee `usuario` en RDS PostgreSQL. |
| **`devices-service`** | `8002` | `/api/v1/devices/*` | CRUD de dispositivos RAEE, lotes, centros, evaluaciones (RN-04), destino final (RN-08), transiciones atómicas y `/full-dossier`. | Consulta síncrona vía HTTP (`httpx`) a `evidences-service` y `network-service`; publica eventos a **SQS**. |
| **`evidences-service`** | `8003` | `/api/v1/evidences/*` | Validación estricta (MIME, extensión, SHA-256, `<= 5 MB`), carga a **Amazon S3** privado y emisión de **Presigned URLs**. | Valida QR contra `devices-service`; guarda en S3 y RDS; publica `EVIDENCE_UPLOADED` a **SQS**. |
| **`network-service`** | `8004` | `/api/v1/network/*` | Motor matemático independiente **Edmonds-Karp** (`BASE` = 3,100 kg/sem, `CONTINGENCIA` = 2,000 kg/sem) y resumen de capacidad. | Lee `arista_red` en RDS (con fallback topológico); responde a `devices-service` y Frontend. |

### 3.2 Funciones Serverless (AWS Lambda + API Gateway)

| Función AWS Lambda | Disparador (Trigger) | Persistencia / Salida | Responsabilidad |
| :--- | :--- | :--- | :--- |
| **`TraceabilityAuditFunction`** | SQS (`RAEEEventsQueue`) + API Gateway (`GET /api/v1/serverless/traceability-audit/{codigo_qr}`) | **DynamoDB** + **SNS** | Consume eventos asíncronos de microservicios con soporte `ReportBatchItemFailures` (DLQ tras 3 intentos), guarda auditoría inmutable en DynamoDB y notifica por SNS cierres de trazabilidad o bajas. |
| **`ComplianceCertificateFunction`** | API Gateway (`GET /api/v1/serverless/compliance-report/{codigo_qr}`) | **DynamoDB** + **S3** | Agrega eventos auditados de DynamoDB y objetos S3 para emitir certificado JSON de cumplimiento ambiental (archiva en S3 con `?archive=true` devolviendo URL prefirmada). |
| **`EvidenceValidatorFunction`** | Amazon S3 (`s3:ObjectCreated:*` en `evidencias/`) | **DynamoDB** + **SNS** | Verifica integridad (`sha256` en metadata), tamaño y extensión de objetos subidos a S3; registra `EVIDENCE_VERIFIED` o `EVIDENCE_REJECTED` y alerta por SNS ante anomalías. |

---

## 4. Flujo de Comunicación entre Servicios

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuario / Frontend SPA
    participant ALB as ALB / API Gateway
    participant Auth as auth-service
    participant Dev as devices-service
    participant Ev as evidences-service
    participant Net as network-service
    participant SQS as Amazon SQS
    participant Lmb as Lambda Audit
    participant DDB as DynamoDB / S3

    U->>ALB: POST /api/v1/auth/login
    ALB->>Auth: Valida credenciales bcrypt
    Auth-->>U: JWT (sub, role, user_id)

    U->>ALB: POST /api/v1/devices (Bearer JWT)
    ALB->>Dev: Inserta dispositivo + historial_estado
    Dev->>SQS: DEVICE_REGISTERED (async)
    SQS->>Lmb: Batch trigger
    Lmb->>DDB: PutItem auditoria inmutable

    U->>ALB: POST /api/v1/evidences/upload/{qr}
    ALB->>Ev: Recibe imagen/PDF
    Ev->>Dev: GET /api/v1/devices/{qr} (valida existencia)
    Ev->>DDB: S3 PutObject + SHA-256 + Presigned URL
    Ev->>SQS: EVIDENCE_UPLOADED (async)

    U->>ALB: GET /api/v1/devices/{qr}/full-dossier
    ALB->>Dev: Orquesta dossier consolidado
    Dev->>Ev: GET /api/v1/evidences/list/{qr}
    Dev->>Net: GET /api/v1/network/capacity-summary
    Dev-->>U: Ficha + Historial + Evidencias + Capacidad Red
```

---

## 5. Seguridad, IAM (Mínimo Privilegio) y Monitoreo (Parte 4)

### 5.1 Principio de Mínimo Privilegio en IAM
* **`ECSTaskExecutionRole`:** Únicamente pull de ECR, escritura en CloudWatch Logs y lectura específica (`secretsmanager:GetSecretValue`) de los 2 secretos `ecoraee/{env}/db-credentials` y `ecoraee/{env}/jwt-secret`.
* **`AuthServiceTaskRole` & `NetworkServiceTaskRole`:** Sin acceso a S3 ni SQS.
* **`DevicesServiceTaskRole`:** Permiso exclusivo `sqs:SendMessage` sobre el ARN exacto de `RAEEEventsQueue`.
* **`EvidencesServiceTaskRole`:** Acceso S3 acotado a `s3:PutObject`, `s3:GetObject`, `s3:DeleteObject` sobre `arn:aws:s3:::<bucket>/evidencias/*` + `sqs:SendMessage`.
* **Lambdas:** Cada función usa políticas SAM independientes (`DynamoDBCrudPolicy` vs `DynamoDBReadPolicy` vs `DynamoDBWritePolicy`) sin comodines `*` en recursos.
* **Cero credenciales en código fuente:** `config.py` valida en `ENVIRONMENT=production` que `SECRET_KEY` tenga `>= 32` caracteres y no use valores de desarrollo; en AWS los secretos provienen de **AWS Secrets Manager**.

### 5.2 Seguridad de Red y Datos
* **Amazon RDS PostgreSQL (`db.t3.micro`):** En subredes privadas (`PubliclyAccessible: false`, `StorageEncrypted: true`), accesible únicamente desde `ECSTasksSecurityGroup` en el puerto `5432`.
* **Amazon S3 Evidencias:** `BlockPublicAcls=true`, `BlockPublicPolicy=true`, `IgnorePublicAcls=true`, `RestrictPublicBuckets=true`, cifrado AES-256 y acceso exclusivo mediante Presigned URLs (15 min).

### 5.3 Monitoreo en Amazon CloudWatch
* **Logs JSON estructurados:** Middleware `RequestObservabilityMiddleware` registra `request_id`, `service`, `method`, `path`, `status_code` y `duration_ms` en `/ecs/ecoraee/{env}/{service}` (retención 14 días), habilitando consultas en **CloudWatch Logs Insights**.
* **ECS Container Insights:** Habilitado en `EcoRAEEECSCluster` para CPU/memoria por tarea Fargate.
* **Dashboard y Alarmas:** `EcoRAEE-Cloud-Parte3-{env}` + alarmas para `HTTPCode_ELB_5XX_Count >= 5`, `RDS CPUUtilization >= 80%`, `Lambda Errors >= 1` y mensajes en `RAEEEventsDLQ >= 1`.

---

## 6. Guía Paso a Paso para Construir el Diagrama en Lucidchart (Íconos Oficiales AWS)

Para cumplir exactamente con el requisito de la Parte 1 (*"diagrama actualizado en Lucidchart, utilizando los íconos oficiales de AWS"*):

1. Abrir **Lucidchart** → **Nuevo Documento** → **Más figuras** → Activar **AWS Architecture (2024/2025)**.
2. Crear los 4 contenedores principales (grupos AWS):
   * **AWS Cloud** (marco externo).
   * **Amazon VPC (`10.0.0.0/16`)** con **2 Availability Zones** o agrupación lógica de **Subredes Públicas** (`10.0.1.0/24`, `10.0.2.0/24`) y **Subredes Privadas** (`10.0.11.0/24`, `10.0.12.0/24`).
3. Colocar los íconos oficiales de AWS siguiendo exactamente esta disposición de izquierda a derecha:
   * **Izquierda (Usuarios & Entrada):** `Users` → `Amazon S3` (Frontend SPA Static Website) + `Application Load Balancer` (ALB) + `Amazon API Gateway` (HTTP API).
   * **Centro Superior (Subredes Públicas dentro de VPC):** `Amazon ECS` + 4 íconos `AWS Fargate` etiquetados:
     * `auth-service (:8001)`
     * `devices-service (:8002)`
     * `evidences-service (:8003)`
     * `network-service (:8004)`
   * **Centro Inferior (Subredes Privadas dentro de VPC):** `Amazon RDS` (`PostgreSQL 16.3 - db.t3.micro`).
   * **Derecha Superior (Capa Serverless & Mensajería):** `Amazon SQS` (+ `DLQ`) → `AWS Lambda` (`TraceabilityAudit`), `AWS Lambda` (`ComplianceCertificate`), `AWS Lambda` (`EvidenceValidator`), `Amazon DynamoDB` (`ecoraee-audit-events`), `Amazon SNS` (`ecoraee-alerts`).
   * **Derecha Inferior / Banda Transversal (Gobernanza y Almacenamiento):** `Amazon S3` (`ecoraee-evidencias-storage`, privado), `Amazon ECR` (4 repositorios), `AWS Secrets Manager`, `AWS IAM`, `Amazon CloudWatch`.
4. Dibujar las flechas etiquetadas con protocolo/puerto:
   * `Users` → `ALB`: `HTTPS/HTTP :80` (`/api/v1/auth*`, `/api/v1/devices*`, `/api/v1/evidences*`, `/api/v1/network*`).
   * `Users` → `API Gateway`: `HTTPS :443` (`/api/v1/serverless/*`).
   * `devices-service` ↔ `evidences-service` & `network-service`: `HTTP interno (ecoraee.local)`.
   * Todos los microservicios → `Amazon RDS`: `PostgreSQL :5432 (SG restringido)`.
   * `evidences-service` → `Amazon S3`: `Boto3 Put/Get + Presigned URLs`.
   * `devices-service` & `evidences-service` → `Amazon SQS`: `Eventos JSON asíncronos`.
   * `Amazon SQS` → `Lambda Audit` → `DynamoDB` + `SNS`.
   * `Amazon S3` → `Lambda Validator` → `DynamoDB` + `SNS`.
   * Todos los servicios → `Amazon CloudWatch`: `Logs JSON & Métricas`.
5. Exportar desde Lucidchart en PNG/PDF y guardar el enlace compartido para la entrega.
