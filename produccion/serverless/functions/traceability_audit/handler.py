import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, List
from uuid import uuid4

import boto3
from boto3.dynamodb.conditions import Key


CRITICAL_EVENT_TYPES = {"FINAL_DESTINATION_RECORDED", "DEVICE_DEACTIVATED", "CONTINGENCIA"}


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


def _get_table(dynamodb_resource=None):
    table_name = os.getenv("AUDIT_TABLE_NAME", "ecoraee-audit-events")
    resource = dynamodb_resource or boto3.resource("dynamodb", region_name=os.getenv("AWS_REGION", "us-east-1"))
    return resource.Table(table_name)


def _process_sqs_event(event: Dict[str, Any], dynamodb_resource=None, sns_client=None) -> Dict[str, Any]:
    table = _get_table(dynamodb_resource)
    topic_arn = os.getenv("ALERTS_TOPIC_ARN", "").strip()
    sns = sns_client or (boto3.client("sns", region_name=os.getenv("AWS_REGION", "us-east-1")) if topic_arn else None)

    batch_item_failures: List[Dict[str, str]] = []
    processed = 0

    for record in event.get("Records", []):
        message_id = record.get("messageId", uuid4().hex)
        try:
            body = json.loads(record.get("body", "{}"))
            codigo_qr = (body.get("codigo_qr") or "SIN-QR").strip()
            event_type = body.get("event_type") or "UNKNOWN_EVENT"
            event_id = body.get("event_id") or message_id
            timestamp = body.get("timestamp") or datetime.now(timezone.utc).isoformat()
            sort_key = f"{timestamp}#{event_id}"

            item = {
                "codigo_qr": codigo_qr,
                "event_timestamp_id": sort_key,
                "event_id": event_id,
                "event_type": event_type,
                "source_service": body.get("source_service", "unknown"),
                "correlation_id": body.get("correlation_id", event_id),
                "payload": json.dumps(body.get("payload", {}), ensure_ascii=False),
                "processed_at": datetime.now(timezone.utc).isoformat(),
            }
            table.put_item(Item=item)

            if topic_arn and sns is not None and event_type in CRITICAL_EVENT_TYPES:
                sns.publish(
                    TopicArn=topic_arn,
                    Subject=f"[EcoRAEE Alert] {event_type} - {codigo_qr}",
                    Message=json.dumps(item, ensure_ascii=False),
                )
            processed += 1
        except Exception as exc:
            print(json.dumps({"level": "ERROR", "message_id": message_id, "error": str(exc)}))
            batch_item_failures.append({"itemIdentifier": message_id})

    return {"processed": processed, "batchItemFailures": batch_item_failures}


def _handle_http_query(event: Dict[str, Any], dynamodb_resource=None) -> Dict[str, Any]:
    path_params = event.get("pathParameters") or {}
    codigo_qr = (path_params.get("codigo_qr") or "").strip()
    if not codigo_qr:
        return _json_response(400, {"error": "El parámetro codigo_qr es obligatorio"})

    table = _get_table(dynamodb_resource)
    result = table.query(
        KeyConditionExpression=Key("codigo_qr").eq(codigo_qr),
        ScanIndexForward=False,
    )
    items = result.get("Items", [])
    return _json_response(
        200,
        {
            "codigo_qr": codigo_qr,
            "total_eventos_auditoria": len(items),
            "eventos": items,
            "fuente": "aws-lambda-dynamodb",
        },
    )


def lambda_handler(event: Dict[str, Any], _context: Any = None, dynamodb_resource=None, sns_client=None) -> Dict[str, Any]:
    """Punto de entrada unificado para trigger SQS y consultas HTTP vía API Gateway."""
    if "Records" in event:
        return _process_sqs_event(event, dynamodb_resource=dynamodb_resource, sns_client=sns_client)
    return _handle_http_query(event, dynamodb_resource=dynamodb_resource)
