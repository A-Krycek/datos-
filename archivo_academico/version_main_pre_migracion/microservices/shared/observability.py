import json
import logging
import os
import time
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import FastAPI, Request
from starlette.middleware.base import BaseHTTPMiddleware


class JsonCloudWatchFormatter(logging.Formatter):
    """Formateador JSON estructurado compatible con Amazon CloudWatch Logs Insights."""

    def __init__(self, service_name: str):
        super().__init__()
        self.service_name = service_name

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "service": getattr(record, "service", self.service_name),
            "request_id": getattr(record, "request_id", "-"),
            "method": getattr(record, "method", None),
            "path": getattr(record, "path", None),
            "status_code": getattr(record, "status_code", None),
            "duration_ms": getattr(record, "duration_ms", None),
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        clean_payload = {k: v for k, v in payload.items() if v is not None}
        return json.dumps(clean_payload, ensure_ascii=False)


def get_service_logger(service_name: str) -> logging.Logger:
    """Retorna un logger configurado para emitir JSON por stdout hacia CloudWatch."""
    logger = logging.getLogger(f"ecoraee.{service_name}")
    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    logger.setLevel(getattr(logging, level_name, logging.INFO))
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(JsonCloudWatchFormatter(service_name))
        logger.addHandler(handler)
        logger.propagate = False
    return logger


class RequestObservabilityMiddleware(BaseHTTPMiddleware):
    """Propaga X-Request-ID, mide latencia y emite logs JSON por cada petición HTTP."""

    def __init__(self, app, service_name: str):
        super().__init__(app)
        self.service_name = service_name
        self.logger = get_service_logger(service_name)

    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or uuid4().hex
        request.state.request_id = request_id
        start = time.perf_counter()
        response = None
        try:
            response = await call_next(request)
            return response
        finally:
            duration_ms = round((time.perf_counter() - start) * 1000.0, 2)
            status_code = response.status_code if response is not None else 500
            if response is not None:
                response.headers["X-Request-ID"] = request_id
                response.headers["X-Service-Name"] = self.service_name
            self.logger.info(
                f"{request.method} {request.url.path} -> {status_code}",
                extra={
                    "service": self.service_name,
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": status_code,
                    "duration_ms": duration_ms,
                },
            )


def attach_observability(app: FastAPI, service_name: str) -> None:
    """Adjunta el middleware de observabilidad CloudWatch al microservicio FastAPI."""
    app.add_middleware(RequestObservabilityMiddleware, service_name=service_name)
