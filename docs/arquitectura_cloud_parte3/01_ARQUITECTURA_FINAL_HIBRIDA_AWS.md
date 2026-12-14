# Arquitectura Final Híbrida de EcoRAEE Cloud en AWS — Parte III

**Institución:** Universidad Internacional del Ecuador (UIDE) / Arizona State University (ASU)  
**Proyecto Integrador — Quinto Semestre**  
**Evolución:** De aplicación monolítica (EC2 + RDS + S3) hacia **Arquitectura Híbrida (Microservicios en ECS Fargate + Capa Serverless en AWS Lambda / API Gateway / SQS / SNS / DynamoDB)**.

---

**Alcance.** Diseño basado en las plantillas de producción. El estado de las cuatro rutas y de las funciones Lambda se verifica por entorno con la [guía de implementación](../guias_ejecucion_e_infraestructura/02_COMO_LEVANTAR_INFRAESTRUCTURA_AWS_DESDE_CERO.md).

## 1. Evolución Arquitectónica (Parte II → Parte III)

En la Parte II, EcoRAEE Cloud operaba como una API FastAPI monolítica ejecutándose con PM2 sobre una única instancia Amazon EC2 (`t3.micro`). Aunque funcional, presentaba acoplamiento entre módulos (autenticación, catálogo RAEE, evidencias S3 y motor matemático Edmonds-Karp) y escalamiento conjunto obligatorio.

En la **Parte III**, la plataforma evoluciona hacia una **arquitectura híbrida modular** que combina:
1. **Alternativa A (Microservicios Contenerizados):** Cuatro servicios FastAPI independientes empaquetados con Docker, publicados en **Amazon ECR**, ejecutados en **Amazon ECS con AWS Fargate**, expuestos mediante un **Application Load Balancer (ALB)** con enrutamiento por prefijo de ruta y descubrimiento interno vía **AWS Cloud Map (`ecoraee.local`)**.
2. **Capa sin servidor.** Tres funciones AWS Lambda atienden auditoría, informes y validación de fotos. La plantilla SAM define las rutas de API Gateway y el consumo de SQS. La plantilla 04 conecta S3 al validador tras obtener su ARN de SAM.

---

**Capacidad y trazabilidad en la versión actual.** El navegador genera y lee las etiquetas QR con los archivos servidos por CloudFront. El enlace contiene el identificador del equipo. El permiso sobre el expediente se verifica al consultar la API. La plantilla 04 incluye una política de escalado por CPU para cada servicio ECS con objetivo de 70 %. Los límites predeterminados de una tarea mínima y una máxima mantienen la capacidad fija. Comprobar los parámetros efectivos antes de presentar cifras de escalabilidad.

## 2. Diagrama de Arquitectura Final (Referencia para Lucidchart)

```mermaid
flowchart TB
    User["Usuarios / Operadores / Auditores"]

    subgraph Edge["Capa de Presentacion y Entrada"]
        CF["Amazon CloudFront"]
        S3Web["Amazon S3 privado<br/>Frontend SPA Vanilla"]
        ALB["Application Load Balancer<br/>(Enrutamiento HTTP por ruta)"]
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

    User -->|HTTPS| CF
    CF -->|Portal| S3Web
    CF -->|HTTPS para /api/* en staging y prod| ALB
    Devices -->|HTTPS con firma SigV4| APIGW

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
    S3Evid -->|ObjectCreated en evidencias/| LambdaVal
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
| **`network-service`** | `8004` | `/api/v1/network/*` | Motor matemático independiente **Edmonds-Karp** (`BASE` = 3,100 kg/sem, `CONTINGENCIA` = 2,000 kg/sem) y resumen de capacidad. | Lee las rutas activas de `arista_red` desde v003. Las cifras indicadas corresponden al ejemplo de campus. |

### 3.2 Funciones Serverless (AWS Lambda + API Gateway)

| Función AWS Lambda | Disparador (Trigger) | Persistencia / Salida | Responsabilidad |
| :--- | :--- | :--- | :--- |
| **`TraceabilityAuditFunction`** | SQS (`RAEEEventsQueue`) + API Gateway (`GET /api/v1/serverless/traceability-audit/{codigo_qr}`) | **DynamoDB** + **SNS** | Consume eventos asíncronos de microservicios con soporte `ReportBatchItemFailures` (DLQ tras 3 intentos), registra eventos en DynamoDB y notifica por SNS cierres de trazabilidad o bajas. |
| **`ComplianceCertificateFunction`** | API Gateway (`GET /api/v1/serverless/compliance-report/{codigo_qr}`) | **DynamoDB** + **S3** | Agrega eventos auditados de DynamoDB y objetos S3 para emitir certificado JSON de cumplimiento ambiental (archiva en S3 con `?archive=true` devolviendo URL prefirmada). |
| **EvidenceValidatorFunction** | S3 ObjectCreated en evidencias/ | DynamoDB y SNS | Recalcula SHA-256 y compara con el metadato. Verifica extensión y tamaño y registra EVIDENCE_VERIFIED o EVIDENCE_REJECTED. |

---

## 4. Flujo de Comunicación entre Servicios

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuario / Frontend SPA
    participant CF as CloudFront
    participant ALB as ALB
    participant Auth as auth-service
    participant Dev as devices-service
    participant Ev as evidences-service
    participant Net as network-service
    participant SQS as Amazon SQS
    participant Lmb as Lambda Audit
    participant DDB as DynamoDB
    participant S3 as S3 privado

    U->>CF: POST /api/v1/auth/login
    CF->>ALB: POST /api/v1/auth/login
    ALB->>Auth: Valida credenciales bcrypt
    Auth-->>U: JWT (sub, role, user_id)

    U->>CF: POST /api/v1/devices (Bearer JWT)
    CF->>ALB: POST /api/v1/devices (Bearer JWT)
    ALB->>Dev: Inserta dispositivo + historial_estado
    Dev->>SQS: DEVICE_REGISTERED (async)
    SQS->>Lmb: Batch trigger
    Lmb->>DDB: PutItem evento de auditoría

    U->>CF: POST /api/v1/evidences/upload/{qr}
    CF->>ALB: POST /api/v1/evidences/upload/{qr}
    ALB->>Ev: Recibe fotografía
    Ev->>Dev: GET /api/v1/devices/{qr} (valida existencia)
    Ev->>S3: Guardar objeto y metadato SHA-256
    Ev->>SQS: EVIDENCE_UPLOADED (async)

    U->>CF: GET /api/v1/devices/{qr}/full-dossier
    CF->>ALB: GET /api/v1/devices/{qr}/full-dossier
    ALB->>Dev: Orquesta dossier consolidado
    Dev->>Ev: GET /api/v1/evidences/list/{qr}
    Dev->>Net: GET /api/v1/network/capacity-summary
    Dev-->>U: Ficha + Historial + Evidencias + Capacidad Red
```

---

## 5. Seguridad, IAM (Mínimo Privilegio) y Monitoreo (Parte 4)

### 5.1 Principio de Mínimo Privilegio en IAM
* **ECSTaskExecutionRole** permite descargar imágenes, escribir logs y obtener el secreto JWT. La tarea de migración tiene su propio rol de ejecución para el secreto maestro.
* **`AuthServiceTaskRole` & `NetworkServiceTaskRole`:** Sin acceso a S3 ni SQS.
* **DevicesServiceTaskRole** permite enviar a la cola indicada y consultar el informe firmado. Cada rol de tarea obtiene rds-db:connect para su usuario específico.
* **`EvidencesServiceTaskRole`:** Acceso S3 acotado a `s3:PutObject`, `s3:GetObject`, `s3:DeleteObject` sobre `arn:aws:s3:::<bucket>/evidencias/*` + `sqs:SendMessage`.
* **Lambda y API Gateway.** SAM exige AWS_IAM para las consultas HTTP. Las políticas de las funciones delimitan los recursos necesarios.
* **Cero credenciales en código fuente:** `config.py` valida en `ENVIRONMENT=production` que `SECRET_KEY` tenga `>= 32` caracteres y no use valores de desarrollo; en AWS los secretos provienen de **AWS Secrets Manager**.

### 5.2 Seguridad de Red y Datos

**Verificación pendiente en AWS.** Confirmar TLS al origen en staging y prod, lista de prefijos de CloudFront, cabecera privada, regla predeterminada 403, usuarios SQL diferenciados y denegación de consultas sin firma. Dev admite HTTP al origen sin los parámetros TLS.

* **Amazon RDS PostgreSQL (`db.t3.micro`):** En subredes privadas (`PubliclyAccessible: false`, `StorageEncrypted: true`), accesible únicamente desde `ECSTasksSecurityGroup` en el puerto `5432`.
* **Amazon S3 Evidencias:** `BlockPublicAcls=true`, `BlockPublicPolicy=true`, `IgnorePublicAcls=true`, `RestrictPublicBuckets=true`, cifrado AES-256 y enlaces prefirmados de lectura por 15 minutos para el navegador. Las tareas y funciones usan permisos IAM.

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
   * **Entrada.** Usuarios → CloudFront → S3 privado para el portal y balanceador de aplicaciones para las API de contenedores. Dibujar API Gateway por separado.
   * **Centro Superior (Subredes Públicas dentro de VPC):** `Amazon ECS` + 4 íconos `AWS Fargate` etiquetados:
     * `auth-service (:8001)`
     * `devices-service (:8002)`
     * `evidences-service (:8003)`
     * `network-service (:8004)`
   * **Centro Inferior (Subredes Privadas dentro de VPC):** `Amazon RDS` (`PostgreSQL 16.16 - db.t3.micro`).
   * **Derecha Superior (Capa Serverless & Mensajería):** `Amazon SQS` (+ `DLQ`) → `AWS Lambda` (`TraceabilityAudit`), `AWS Lambda` (`ComplianceCertificate`), `AWS Lambda` (`EvidenceValidator`), `Amazon DynamoDB` (`ecoraee-audit-events`), `Amazon SNS` (`ecoraee-alerts`).
   * **Derecha Inferior / Banda Transversal (Gobernanza y Almacenamiento):** `Amazon S3` (`ecoraee-evidencias-storage`, privado), `Amazon ECR` (4 repositorios), `AWS Secrets Manager`, `AWS IAM`, `Amazon CloudWatch`.
4. Dibujar las flechas etiquetadas con protocolo/puerto:
   * Navegador → CloudFront por HTTPS. CloudFront → ALB por HTTPS en staging y prod con cuatro reglas de servicio.
   * Devices → API Gateway mediante firma SigV4 para el informe. Consulta de auditoría con una identidad autorizada.
   * `devices-service` ↔ `evidences-service` & `network-service`: `HTTP interno (ecoraee.local)`.
   * Todos los microservicios → `Amazon RDS`: `PostgreSQL :5432 (SG restringido)`.
   * `evidences-service` → `Amazon S3`: `Boto3 Put/Get + Presigned URLs`.
   * `devices-service` & `evidences-service` → `Amazon SQS`: `Eventos JSON asíncronos`.
   * `Amazon SQS` → `Lambda Audit` → `DynamoDB` + `SNS`.
   * S3 → Lambda Validator → DynamoDB y SNS. La asociación está declarada y requiere comprobación en AWS.
   * Todos los servicios → `Amazon CloudWatch`: `Logs JSON & Métricas`.
5. Exportar desde Lucidchart en PNG/PDF y guardar el enlace compartido para la entrega.
