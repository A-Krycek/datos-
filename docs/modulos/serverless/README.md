# Capa Serverless — EcoRAEE Cloud (Parte III)

Esta carpeta implementa los componentes sin servidor de EcoRAEE Cloud sobre AWS:

- **`EcoRAEEHttpApi` (Amazon API Gateway HTTP API):** Expone endpoints públicos con CORS, throttling y Access Logs hacia CloudWatch.
- **`TraceabilityAuditFunction` (AWS Lambda):**
  - Se dispara automáticamente con **Amazon SQS** (`RAEEEventsQueue`, con `ReportBatchItemFailures` y respaldo `RAEEEventsDLQ`).
  - Persiste cada evento de dominio (`DEVICE_REGISTERED`, `STATE_CHANGED`, `EVALUATION_RECORDED`, `EVIDENCE_UPLOADED`, `FINAL_DESTINATION_RECORDED`) en **Amazon DynamoDB** (`ecoraee-audit-events`).
  - Envía notificaciones críticas a **Amazon SNS** (`EcoRAEEAlertsTopic`).
  - Expone `GET /api/v1/serverless/traceability-audit/{codigo_qr}` vía API Gateway.
- **`ComplianceCertificateFunction` (AWS Lambda):**
  - Expone `GET /api/v1/serverless/compliance-report/{codigo_qr}` vía API Gateway.
  - Consulta la línea de auditoría en DynamoDB y las evidencias digitales en **Amazon S3**, generando un reporte consolidado (y archivo JSON firmado opcional con `?archive=true`).
- **`EvidenceValidatorFunction` (AWS Lambda):**
  - Valida objetos subidos a `evidencias/*` en Amazon S3 (extensión, tamaño `<= 5 MB` y metadato `sha256`), registrando el resultado en DynamoDB y alertando por SNS ante anomalías.

## Despliegue rápido con AWS SAM

```bash
cd serverless
sam build
sam deploy --guided --parameter-overrides EnvironmentName=dev EvidencesBucketName=<TU_BUCKET_S3>
```
