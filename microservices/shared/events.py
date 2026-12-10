import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from uuid import uuid4

import boto3

from microservices.shared.database import get_connection
from microservices.shared.observability import get_service_logger


class EventPublisher:
    """Publicador desacoplado de eventos de dominio hacia Amazon SQS o auditoría local."""

    def __init__(self, source_service: str):
        self.source_service = source_service
        self.logger = get_service_logger(source_service)

    def publish(
        self,
        event_type: str,
        codigo_qr: Optional[str],
        payload: Dict[str, Any],
        correlation_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        event_id = uuid4().hex
        event_body = {
            "event_id": event_id,
            "event_type": event_type,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source_service": self.source_service,
            "codigo_qr": codigo_qr,
            "correlation_id": correlation_id or event_id,
            "payload": payload,
        }

        queue_url = os.getenv("SQS_QUEUE_URL", "").strip()
        region = os.getenv("AWS_REGION", "us-east-1")
        delivery_mode = "local"

        if queue_url:
            try:
                sqs = boto3.client("sqs", region_name=region)
                sqs.send_message(
                    QueueUrl=queue_url,
                    MessageBody=json.dumps(event_body, ensure_ascii=False),
                    MessageAttributes={
                        "event_type": {"DataType": "String", "StringValue": event_type},
                        "source_service": {"DataType": "String", "StringValue": self.source_service},
                    },
                )
                delivery_mode = "sqs"
            except Exception as exc:
                self.logger.warning(
                    f"No se pudo enviar evento {event_type} a SQS; se conserva respaldo local: {exc}",
                    extra={"request_id": event_body["correlation_id"]},
                )
                delivery_mode = "local_fallback"

        self._record_audit_log(event_body, delivery_mode)
        self.logger.info(
            f"Evento publicado: {event_type} ({delivery_mode})",
            extra={"request_id": event_body["correlation_id"]},
        )
        return {"event_id": event_id, "delivery_mode": delivery_mode, "event": event_body}

    def _record_audit_log(self, event_body: Dict[str, Any], delivery_mode: str) -> None:
        conn = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO auditoria_eventos
                   (event_id, event_type, source_service, codigo_qr, correlation_id, payload_json, delivery_mode)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    event_body["event_id"],
                    event_body["event_type"],
                    event_body["source_service"],
                    event_body.get("codigo_qr"),
                    event_body.get("correlation_id"),
                    json.dumps(event_body, ensure_ascii=False),
                    delivery_mode,
                ),
            )
            conn.commit()
        except Exception as exc:
            self.logger.warning(f"No se pudo persistir evento en auditoria_eventos: {exc}")
        finally:
            if conn is not None:
                conn.close()
