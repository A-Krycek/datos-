# Capa Serverless — EcoRAEE Cloud (Parte III)

La [plantilla SAM](../../../produccion/serverless/template.yaml) define tres funciones. Para demostrar su ejecución hace falta comprobar los eventos en el entorno desplegado.

- **EcoRAEEHttpApi** requiere autorización IAM y solicitudes firmadas. El portal obtiene el informe por devices-service.
- **`TraceabilityAuditFunction` (AWS Lambda):**
  - Se dispara automáticamente con **Amazon SQS** (`RAEEEventsQueue`, con `ReportBatchItemFailures` y respaldo `RAEEEventsDLQ`).
  - Persiste cada evento de dominio (`DEVICE_REGISTERED`, `STATE_CHANGED`, `EVALUATION_RECORDED`, `EVIDENCE_UPLOADED`, `FINAL_DESTINATION_RECORDED`) en **Amazon DynamoDB** (`ecoraee-audit-events`).
  - Envía notificaciones críticas a **Amazon SNS** (`EcoRAEEAlertsTopic`).
  - Expone `GET /api/v1/serverless/traceability-audit/{codigo_qr}` vía API Gateway.
- **`ComplianceCertificateFunction` (AWS Lambda):**
  - Expone `GET /api/v1/serverless/compliance-report/{codigo_qr}` vía API Gateway.
  - Consulta la línea de auditoría en DynamoDB y las evidencias digitales en **Amazon S3**, generando un reporte consolidado (y archivo JSON opcional con enlace prefirmado al usar `?archive=true`).
- **`EvidenceValidatorFunction` (AWS Lambda):**
  - Valida objetos subidos a `evidencias/*` en Amazon S3 (extensión, tamaño `<= 5 MB` y metadato `sha256`), registrando el resultado en DynamoDB y alertando por SNS ante anomalías.

La plantilla 04 recibe el ARN de SAM y conecta los objetos nuevos de evidencias/ al validador. Este recalcula SHA-256 y lo compara con el metadato. El informe busca FINAL_DESTINATION_RECORDED para mostrar CERRADO_CERTIFICADO. Verificar los eventos en la cuenta de ensayo.

## Compilación desde la raíz del repositorio

```bash
cd produccion/serverless
sam build
```

Para publicar ambos stacks, consultar la [guía de AWS](../../guias_ejecucion_e_infraestructura/02_COMO_LEVANTAR_INFRAESTRUCTURA_AWS_DESDE_CERO.md).
