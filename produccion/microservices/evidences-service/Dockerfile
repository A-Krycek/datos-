FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    SERVICE_NAME=evidences-service \
    PORT=8003

WORKDIR /app

COPY evidences-service/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /tmp/requirements.txt && \
    rm -f /tmp/requirements.txt

COPY __init__.py /app/microservices/__init__.py
COPY shared /app/microservices/shared
COPY evidences-service /app/microservices/evidences-service

RUN useradd --create-home --shell /bin/bash appuser && chown -R appuser:appuser /app
RUN install -d -o appuser -g appuser /var/lib/ecoraee/evidences
USER appuser

EXPOSE 8003

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8003/health')" || exit 1

CMD ["fastapi", "run", "/app/microservices/evidences-service/app/main.py", "--host", "0.0.0.0", "--port", "8003"]
