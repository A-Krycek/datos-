# EcoRAEE Cloud — Backend API

API REST FastAPI para gestión, trazabilidad y optimización de RAEE.

## Arquitectura

- FastAPI + Pydantic.
- Persistencia SQL nativa mediante `sqlite3` y `psycopg2`.
- SQLite solo para desarrollo y pruebas temporales; producción usa PostgreSQL/RDS.
- JWT con RBAC y hashes bcrypt mediante Passlib.
- Evidencias privadas en S3 con URLs prefirmadas y registro en la tabla MVP `evidencia`.
- Algoritmo Edmonds-Karp para la red logística.

## Desarrollo local

```bash
# Desde la raíz del repositorio
python -m venv .venv
.\.venv\Scripts\activate       # Windows
pip install -r backend/requirements.txt
copy backend\.env.example .env  # completar SECRET_KEY antes de arrancar
python -m backend.scripts.seed_dev --password "CAMBIAR_EN_CADA_ENTORNO"
fastapi run backend/app/main.py --host 127.0.0.1 --port 8000
```

La API queda disponible en `/docs` y `/health`. El seed de usuarios está prohibido cuando `ENVIRONMENT=production`.

## Pruebas y calidad

Desde la raíz del proyecto:

```bash
python -m ruff check backend
python -m pytest backend/tests -q
```

Los tests crean una SQLite temporal por ejecución y cubren CP-01 a CP-16, además de credencial inválida, JWT alterado, RBAC 403, archivo inválido y CORS.

## Configuración de producción

Definir por entorno `DATABASE_URL`, `SECRET_KEY`, `S3_BUCKET_NAME`, `AWS_REGION` y `CORS_ORIGINS`. En producción el backend rechaza claves JWT de desarrollo, bases SQLite y buckets vacíos.
