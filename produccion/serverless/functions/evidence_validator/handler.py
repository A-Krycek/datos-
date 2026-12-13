import hashlib
import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, List
from urllib.parse import unquote_plus
from uuid import uuid4

import boto3


MAX_EVIDENCE_BYTES = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".pdf"}


def _extract_qr_from_key(s3_key: str) -> str:
    parts = [p for p in s3_key.split("/") if p]
    if len(parts) >= 2 and parts[0] == "evidencias":
        return parts[1]
    return "SIN-QR"


def lambda_handler(
    event: Dict[str, Any],
    _context: Any = None,
    s3_client=None,
    dynamodb_resource=None,
    sns_client=None,
) -> Dict[str, Any]:
    """Valida metadatos e integridad de objetos recién creados en el bucket S3 de evidencias."""
    region = os.getenv("AWS_REGION", "us-east-1")
    table_name = os.getenv("AUDIT_TABLE_NAME", "ecoraee-audit-events")
    topic_arn = os.getenv("ALERTS_TOPIC_ARN", "").strip()

    s3 = s3_client or boto3.client("s3", region_name=region)
    ddb = dynamodb_resource or boto3.resource("dynamodb", region_name=region)
    table = ddb.Table(table_name)
    sns = sns_client or (boto3.client("sns", region_name=region) if topic_arn else None)

    results: List[Dict[str, Any]] = []
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])
        size = int(record["s3"]["object"].get("size", 0))
        codigo_qr = _extract_qr_from_key(key)
        ext = os.path.splitext(key)[1].lower()

        reasons: List[str] = []
        if size <= 0 or size > MAX_EVIDENCE_BYTES:
            reasons.append(f"Tamano fuera de rango permitido ({size} bytes)")
        if ext not in ALLOWED_EXTENSIONS:
            reasons.append(f"Extension no autorizada ({ext})")

        sha256_meta = ""
        if not reasons:
            # Transient storage errors should trigger a retry instead of a false rejection.
            result = s3.get_object(Bucket=bucket, Key=key, Range=f"bytes=0-{MAX_EVIDENCE_BYTES}")
            sha256_meta = (result.get("Metadata") or {}).get("sha256", "")
            body = result["Body"]
            try:
                content = body.read(MAX_EVIDENCE_BYTES + 1)
            finally:
                body.close()
            if len(content) != size:
                reasons.append("Longitud del archivo diferente del evento")
            if hashlib.sha256(content).hexdigest() != sha256_meta:
                reasons.append("La huella SHA-256 no coincide")

        validation_status = "VERIFIED" if not reasons else "REJECTED"
        now_iso = datetime.now(timezone.utc).isoformat()
        event_id = uuid4().hex

        audit_item = {
            "codigo_qr": codigo_qr,
            "event_timestamp_id": f"{now_iso}#{event_id}",
            "event_id": event_id,
            "event_type": f"EVIDENCE_{validation_status}",
            "source_service": "evidence-validator-lambda",
            "correlation_id": event_id,
            "payload": json.dumps(
                {
                    "bucket": bucket,
                    "s3_key": key,
                    "size_bytes": size,
                    "sha256": sha256_meta,
                    "reasons": reasons,
                },
                ensure_ascii=False,
            ),
            "processed_at": now_iso,
        }
        table.put_item(Item=audit_item)

        if validation_status == "REJECTED" and topic_arn and sns is not None:
            sns.publish(
                TopicArn=topic_arn,
                Subject=f"[EcoRAEE S3 Alert] Evidencia rechazada - {codigo_qr}",
                Message=json.dumps(audit_item, ensure_ascii=False),
            )

        results.append({"s3_key": key, "codigo_qr": codigo_qr, "status": validation_status, "reasons": reasons})

    return {"validated": len(results), "results": results}
