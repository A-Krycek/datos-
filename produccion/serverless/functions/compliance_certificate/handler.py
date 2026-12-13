import json
import os
from datetime import datetime, timezone
from typing import Any, Dict

import boto3
from boto3.dynamodb.conditions import Key


def _json_response(status_code: int, body: Dict[str, Any]) -> Dict[str, Any]:
    headers = {"Content-Type": "application/json"}
    cors_origin = os.getenv("CORS_ALLOW_ORIGIN", "").strip()
    if cors_origin:
        headers["Access-Control-Allow-Origin"] = cors_origin
    return {
        "statusCode": status_code,
        "headers": headers,
        "body": json.dumps(body, ensure_ascii=False, default=str),
    }


def lambda_handler(event: Dict[str, Any], _context: Any = None, dynamodb_resource=None, s3_client=None) -> Dict[str, Any]:
    """
    Genera un reporte consolidado de cumplimiento RAEE a partir de los eventos auditados
    en DynamoDB y las evidencias digitales almacenadas en S3.
    """
    path_params = event.get("pathParameters") or {}
    query_params = event.get("queryStringParameters") or {}
    codigo_qr = (path_params.get("codigo_qr") or "").strip()
    if not codigo_qr:
        return _json_response(400, {"error": "Debe especificar codigo_qr"})

    region = os.getenv("AWS_REGION", "us-east-1")
    table_name = os.getenv("AUDIT_TABLE_NAME", "ecoraee-audit-events")
    bucket_name = os.getenv("EVIDENCES_BUCKET_NAME", "").strip()

    ddb = dynamodb_resource or boto3.resource("dynamodb", region_name=region)
    table = ddb.Table(table_name)
    ddb_resp = table.query(KeyConditionExpression=Key("codigo_qr").eq(codigo_qr), ScanIndexForward=True)
    audit_events = ddb_resp.get("Items", [])

    evidences = []
    if bucket_name:
        s3 = s3_client or boto3.client("s3", region_name=region)
        listed = s3.list_objects_v2(Bucket=bucket_name, Prefix=f"evidencias/{codigo_qr}/")
        for obj in listed.get("Contents", []):
            evidences.append(
                {
                    "s3_key": obj["Key"],
                    "size_bytes": obj.get("Size", 0),
                    "last_modified": str(obj.get("LastModified", "")),
                }
            )

    if not audit_events and not evidences:
        return _json_response(
            404,
            {"error": f"No existen eventos auditados ni evidencias en S3 para '{codigo_qr}'"},
        )

    event_types = [e.get("event_type", "") for e in audit_events]
    closure_achieved = "FINAL_DESTINATION_RECORDED" in event_types
    report = {
        "codigo_qr": codigo_qr,
        "generado_en": datetime.now(timezone.utc).isoformat(),
        "arquitectura": "EcoRAEE Cloud Serverless (Lambda + DynamoDB + S3)",
        "total_eventos_auditados": len(audit_events),
        "total_evidencias_s3": len(evidences),
        "estado_cumplimiento": "CERRADO_CERTIFICADO" if closure_achieved else "EN_SEGUIMIENTO",
        "linea_auditoria": audit_events,
        "evidencias_s3": evidences,
    }

    if bucket_name and (query_params.get("archive") or "").lower() == "true":
        s3 = s3_client or boto3.client("s3", region_name=region)
        report_key = f"reportes/{codigo_qr}/compliance_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.json"
        s3.put_object(
            Bucket=bucket_name,
            Key=report_key,
            Body=json.dumps(report, ensure_ascii=False, indent=2).encode("utf-8"),
            ContentType="application/json",
        )
        report["report_s3_key"] = report_key
        report["report_presigned_url"] = s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": bucket_name, "Key": report_key},
            ExpiresIn=900,
        )

    return _json_response(200, report)
