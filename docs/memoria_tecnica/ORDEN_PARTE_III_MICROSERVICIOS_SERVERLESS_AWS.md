# REQUERIMIENTO OFICIAL — INTEGRACIÓN Y EVOLUCIÓN ARQUITECTÓNICA AWS (PARTE III)

**Asignatura / Eje:** Arquitectura en la Nube / Proyecto Integrador EcoRAEE Cloud (Quinto Semestre — UIDE / ASU)  
**Estado:** Implementado en código e infraestructura en GitHub (`PR #4`, commit `e6da943`), pendiente de despliegue final y grabación en cuenta AWS del equipo.

---

## 1. Objetivo General
Evolucionar **EcoRAEE Cloud** desde la arquitectura monolítica de entregas anteriores hacia una arquitectura **escalable, modular y funcional** en **AWS** basada en **microservicios** y/o **servicios sin servidor (Serverless)**, aplicando todas las observaciones previas y manteniendo la trazabilidad completa de los dispositivos RAEE de extremo a extremo.

---

## 2. Resumen Esencial de lo Exigido por Parte

### Parte 1 — Diseño de la Arquitectura Final
* Separar módulos en servicios independientes con responsabilidades claras y comunicación definida.
* Definir servicios AWS de cómputo, acceso a base de datos (RDS / DynamoDB), almacenamiento de archivos (S3), seguridad (IAM, mínimo privilegio), escalabilidad y monitorización (CloudWatch).
* **Entregable visual obligatorio:** Diagrama actualizado en **Lucidchart** utilizando los **íconos oficiales de AWS**.

### Parte 2 — Implementación (Alternativa A, Alternativa B o Híbrida)
* **Alternativa A (Microservicios):**
  * Mínimo **3 microservicios independientes**, cada uno con su API y su propio `Dockerfile`.
  * Imágenes almacenadas en **Amazon ECR** y desplegadas en **Amazon ECS con AWS Fargate**.
  * Variables de entorno, actualización independiente y comunicación con el frontend.
* **Alternativa B (Serverless):**
  * Funciones **AWS Lambda** conectadas a **Amazon API Gateway** y **Amazon RDS / DynamoDB** + **Amazon S3**.
  * Roles **IAM**, validación y manejo de errores.
* **Decisión adoptada por el equipo (`PR #4`):** **Arquitectura Híbrida (A + B)** — 4 microservicios contenerizados en ECS Fargate (`auth-service`, `devices-service`, `evidences-service`, `network-service` + Gateway Nginx/ALB) combinados con 3 funciones AWS Lambda (`traceability_audit`, `compliance_certificate`, `evidence_validator`) + API Gateway + SQS/DLQ + SNS + DynamoDB + S3 + RDS PostgreSQL.

### Parte 3 — Integración y Comunicación
* Frontend conectado a los servicios desplegados.
* Persistencia correcta en RDS / DynamoDB y evidencias en S3.
* Comunicación entre servicios (síncrona HTTP interna y asíncrona mediante **Amazon SQS / SNS** cuando corresponda) sin perder trazabilidad RAEE ni ocultar errores.

### Parte 4 — Seguridad, Monitoreo y Optimización
* Roles y políticas **IAM** bajo **principio de mínimo privilegio** (sin credenciales en código fuente).
* Monitoreo con **Amazon CloudWatch** (revisión de logs, detección de errores, consumo de recursos y escalabilidad).

### Parte 5 — Validación Final y Entrega
* **Entregables requeridos:**
  1. Código fuente actualizado (frontend, backend, microservicios y/o serverless).
  2. Diagrama de arquitectura final en **Lucidchart** (enlace o archivo con íconos AWS).
  3. Evidencias de recursos AWS desplegados y configurados.
  4. **Video de demostración (máximo 10 minutos totales)** con participación obligatoria de **todos los integrantes** explicando su aporte individual y mostrando **ejecución real en vivo** (no solo capturas o diagramas) de: aplicación web funcional, arquitectura, microservicios/serverless desplegados, integración + persistencia, IAM y CloudWatch.
* **Control de costos:** Evitar dejar recursos AWS activos innecesariamente tras finalizar pruebas y grabación (ejecutar `teardown`).

---

## 3. Trazabilidad con Implementación en el Repositorio
* **Diseño e instrucciones Lucidchart:** [`docs/arquitectura_cloud_parte3/01_ARQUITECTURA_FINAL_HIBRIDA_AWS.md`](../arquitectura_cloud_parte3/01_ARQUITECTURA_FINAL_HIBRIDA_AWS.md)
* **Guía de despliegue, teardown y guion de video (10 min):** [`docs/arquitectura_cloud_parte3/02_GUIA_DESPLIEGUE_Y_DEMO_VIDEO.md`](../arquitectura_cloud_parte3/02_GUIA_DESPLIEGUE_Y_DEMO_VIDEO.md)
* **Registro de cambios del PR #4:** [`CAMBIOS_PARTE_3_AWS.md`](../historial/CAMBIOS_PARTE_3_AWS.md)
