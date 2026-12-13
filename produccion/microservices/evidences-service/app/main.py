import hashlib
import io
import os
import re
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import quote
from uuid import uuid4

import boto3
import httpx
from botocore.exceptions import ClientError
from fastapi import APIRouter, Depends, FastAPI, File, HTTPException, Request, Response, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

root_path = Path(__file__).resolve().parents[3]
if str(root_path) not in sys.path:
    sys.path.insert(0, str(root_path))

from microservices.shared import photos  # noqa: E402
from microservices.shared.config import load_settings  # noqa: E402
from microservices.shared.database import check_db_health, get_db  # noqa: E402
from microservices.shared.events import EventPublisher  # noqa: E402
from microservices.shared.observability import attach_observability  # noqa: E402
from microservices.shared.schemas import HealthResponse  # noqa: E402
from microservices.shared.security import RoleChecker, build_forward_headers  # noqa: E402

MAX_FILE_SIZE = 5 * 1024 * 1024
ALLOWED_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "application/pdf": ".pdf",
}

settings = load_settings("evidences-service", 8003)
_is_prod = settings.ENVIRONMENT.lower() == "production"
event_publisher = EventPublisher("evidences-service")
_PDF_ACTIVE_CONTENT_RE = re.compile(rb"/(JavaScript|JS|Launch|OpenAction|AA)\b")


def _is_valid_pdf(payload: bytes) -> bool:
    if not payload.startswith(b"%PDF-") or b"%%EOF" not in payload[-2048:]:
        return False
    return _PDF_ACTIVE_CONTENT_RE.search(payload) is None


app = FastAPI(
    title="EcoRAEE Evidences S3 Service",
    description="Microservicio dedicado a validación, carga segura y firma temporal (Presigned URLs) en Amazon S3.",
    version="3.0.0",
    docs_url=None if _is_prod else "/api/v1/evidences/docs",
    openapi_url=None if _is_prod else "/api/v1/evidences/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
)
attach_observability(app, "evidences-service")

router = APIRouter(prefix=f"{settings.API_V1_STR}/evidences", tags=["Evidencias Digitales S3"])


def _safe_qr(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", value)[:80].strip(".") or "equipo"


def _extension(filename: str | None, content_type: str) -> str:
    suffix = PurePosixPath(filename or "").suffix.lower()
    expected = ALLOWED_TYPES[content_type]
    if suffix not in {expected, ".jpeg" if expected == ".jpg" else expected}:
        raise HTTPException(status_code=415, detail="La extensión no coincide con el MIME permitido")
    return expected


async def _resolve_device_id(codigo_qr: str, request: Request, db) -> int:
    if not codigo_qr or codigo_qr in {".", ".."} or "/" in codigo_qr or "\\" in codigo_qr:
        raise HTTPException(status_code=422, detail="Código QR no válido.")
    devices_url = os.getenv("DEVICES_SERVICE_URL", settings.DEVICES_SERVICE_URL).rstrip("/")
    if devices_url:
        try:
            async with httpx.AsyncClient(timeout=4.0) as client:
                res = await client.get(
                    f"{devices_url}/api/v1/devices/{quote(codigo_qr, safe='')}",
                    headers=build_forward_headers(request),
                )
            if res.status_code == 200:
                return int(res.json()["id_dispositivo"])
            if res.status_code == 404:
                raise HTTPException(status_code=404, detail="Dispositivo no encontrado")
        except HTTPException:
            raise
        except httpx.HTTPError:
            pass

    cursor = db.cursor()
    cursor.execute("SELECT id_dispositivo FROM dispositivo WHERE codigo_qr = ?", (codigo_qr,))
    device = cursor.fetchone()
    if not device:
        raise HTTPException(status_code=404, detail="Dispositivo no encontrado")
    return device["id_dispositivo"] if isinstance(device, dict) else device[0]


def _is_local_storage() -> bool:
    return os.getenv("STORAGE_MODE", settings.STORAGE_MODE).lower() == "local"


def _local_storage_root() -> Path:
    return Path(os.getenv("LOCAL_STORAGE_DIR", settings.LOCAL_STORAGE_DIR))


@router.post("/upload/{codigo_qr}")
async def subir_evidencia_s3(
    codigo_qr: str,
    request: Request,
    file: UploadFile = File(...),
    db=Depends(get_db),
    current_user: dict = Depends(RoleChecker(["ROL_ADMIN", "ROL_OPERADOR", "ROL_TECNICO"])),
):
    content_type = (file.content_type or "").lower()
    if content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=415, detail="Tipo de archivo no permitido")

    extension = _extension(file.filename, content_type)
    payload = await file.read(MAX_FILE_SIZE + 1)
    if not payload:
        raise HTTPException(status_code=400, detail="El archivo está vacío")
    if len(payload) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="El archivo supera el límite de 5 MB")

    if content_type in photos.MIMES and not photos.readable(payload, content_type):
        raise HTTPException(422, "La foto es ilegible, animada, supera 25 megapíxeles o tiene otro formato.")
    if content_type == "application/pdf" and not _is_valid_pdf(payload):
        raise HTTPException(422, "El PDF no es válido o contiene acciones activas no permitidas.")
    device_id = await _resolve_device_id(codigo_qr, request, db)
    file_hash = hashlib.sha256(payload).hexdigest()
    file_key = f"evidencias/{_safe_qr(codigo_qr)}/{uuid4().hex}{extension}"
    bucket_name = os.getenv("S3_BUCKET_NAME", settings.S3_BUCKET_NAME)
    region = os.getenv("AWS_REGION", settings.AWS_REGION)

    if _is_local_storage():
        target = _local_storage_root() / file_key
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
        cursor = db.cursor()
        cursor.execute(
            """INSERT INTO evidencia
               (id_dispositivo, id_usuario, s3_key, nombre_archivo_original,
                formato_mime, peso_bytes, hash_sha256)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (device_id, current_user["user_id"], file_key, file.filename or "evidencia", content_type, len(payload), file_hash),
        )
        db.commit()
        url = f"/api/v1/evidences/local/{file_key}"
        event_publisher.publish(
            "EVIDENCE_UPLOADED",
            codigo_qr,
            {"s3_key": file_key, "sha256": file_hash, "peso_bytes": len(payload), "storage": "local"},
            correlation_id=getattr(request.state, "request_id", None),
        )
        return {
            "status": "success",
            "codigo_qr": codigo_qr,
            "bucket": bucket_name or "local-dev-storage",
            "s3_key": file_key,
            "url_segura": url,
            "file_url": url,
            "hash_sha256": file_hash,
            "peso_bytes": len(payload),
        }

    if not bucket_name:
        raise HTTPException(status_code=503, detail="S3_BUCKET_NAME no configurado en el servicio")

    s3 = boto3.client("s3", region_name=region)
    try:
        s3.upload_fileobj(
            io.BytesIO(payload),
            bucket_name,
            file_key,
            ExtraArgs={"ContentType": content_type, "Metadata": {"sha256": file_hash}},
        )
        cursor = db.cursor()
        cursor.execute(
            """INSERT INTO evidencia
               (id_dispositivo, id_usuario, s3_key, nombre_archivo_original,
                formato_mime, peso_bytes, hash_sha256)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (device_id, current_user["user_id"], file_key, file.filename or "evidencia", content_type, len(payload), file_hash),
        )
        db.commit()
        presign_params = {"Bucket": bucket_name, "Key": file_key}
        if content_type == "application/pdf":
            presign_params["ResponseContentDisposition"] = "attachment"
        url = s3.generate_presigned_url(
            "get_object",
            Params=presign_params,
            ExpiresIn=900,
        )
        event_publisher.publish(
            "EVIDENCE_UPLOADED",
            codigo_qr,
            {"s3_key": file_key, "sha256": file_hash, "peso_bytes": len(payload), "storage": "s3"},
            correlation_id=getattr(request.state, "request_id", None),
        )
        return {
            "status": "success",
            "codigo_qr": codigo_qr,
            "bucket": bucket_name,
            "s3_key": file_key,
            "url_segura": url,
            "file_url": url,
            "hash_sha256": file_hash,
            "peso_bytes": len(payload),
        }
    except ClientError as exc:
        try:
            s3.delete_object(Bucket=bucket_name, Key=file_key)
        except ClientError:
            pass
        raise HTTPException(status_code=502, detail="No se pudo guardar la evidencia en S3") from exc
    except Exception as exc:
        try:
            s3.delete_object(Bucket=bucket_name, Key=file_key)
        except ClientError:
            pass
        raise HTTPException(status_code=500, detail="No se pudo registrar la evidencia") from exc


@router.get("/local/{file_key:path}")
def read_local_evidence(
    file_key: str,
    db=Depends(get_db),
    _user=Depends(RoleChecker(["ROL_ADMIN", "ROL_OPERADOR", "ROL_TECNICO", "ROL_LOGISTICA", "ROL_AUDITOR"])),
):
    if not _is_local_storage():
        raise HTTPException(404, "Evidencia no disponible")
    cursor = db.cursor()
    cursor.execute("SELECT formato_mime FROM evidencia WHERE s3_key = ?", (file_key,))
    row = cursor.fetchone()
    root = _local_storage_root().resolve()
    path = (root / file_key).resolve()
    if not row or not path.is_relative_to(root) or not path.is_file():
        raise HTTPException(404, "Evidencia no disponible")
    headers = {
        "Cache-Control": "private, no-store",
        "X-Content-Type-Options": "nosniff",
        "Content-Security-Policy": "default-src 'none'; sandbox",
    }
    if row["formato_mime"] == "application/pdf":
        headers["Content-Disposition"] = "attachment"
    return FileResponse(path, media_type=row["formato_mime"], headers=headers)


@router.get("/list/{codigo_qr}")
def listar_evidencias_s3(
    codigo_qr: str,
    db=Depends(get_db),
    _current_user: dict = Depends(RoleChecker(["ROL_ADMIN", "ROL_OPERADOR", "ROL_TECNICO", "ROL_LOGISTICA", "ROL_AUDITOR"])),
):
    cursor = db.cursor()
    cursor.execute(
        """SELECT e.* FROM evidencia e
           JOIN dispositivo d ON d.id_dispositivo = e.id_dispositivo
           WHERE d.codigo_qr = ? ORDER BY e.fecha_subida DESC""",
        (codigo_qr,),
    )
    rows = cursor.fetchall()
    bucket_name = os.getenv("S3_BUCKET_NAME", settings.S3_BUCKET_NAME)
    region = os.getenv("AWS_REGION", settings.AWS_REGION)
    local_mode = _is_local_storage()
    s3 = None if local_mode else boto3.client("s3", region_name=region)

    evidencias = []
    for row in rows:
        item = dict(row)
        if local_mode:
            url = f"/api/v1/evidences/local/{item['s3_key']}"
        else:
            presign_params = {"Bucket": bucket_name, "Key": item["s3_key"]}
            if item["formato_mime"] == "application/pdf":
                presign_params["ResponseContentDisposition"] = "attachment"
            url = s3.generate_presigned_url(
                "get_object",
                Params=presign_params,
                ExpiresIn=900,
            )
        evidencias.append(
            {
                "id_evidencia": item["id_evidencia"],
                "s3_key": item["s3_key"],
                "mime": item["formato_mime"],
                "peso_bytes": item["peso_bytes"],
                "hash_sha256": item["hash_sha256"],
                "fecha": str(item["fecha_subida"]),
                "file_url": url,
                "file_name": item["nombre_archivo_original"],
                "is_local": local_mode,
            }
        )
    return {
        "codigo_qr": codigo_qr,
        "total_evidencias": len(evidencias),
        "evidencias": evidencias,
        "evidences": evidencias,
    }


@router.get("/check-photo/{device_id}")
def check_photo(device_id: int, db=Depends(get_db),
                user=Depends(RoleChecker(["ROL_ADMIN", "ROL_LOGISTICA"]))):
    return {"available": photos.available(db.cursor(), device_id, settings)}


@router.delete("/{id_evidencia}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_evidencia(
    id_evidencia: int,
    db=Depends(get_db),
    _current_user: dict = Depends(RoleChecker(["ROL_ADMIN"])),
):
    cursor = db.cursor()
    cursor.execute("SELECT * FROM evidencia WHERE id_evidencia = ?", (id_evidencia,))
    row = cursor.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Evidencia no encontrada")

    from microservices.shared.custody import lock_inventory
    lock_inventory(cursor)
    cursor.execute("""SELECT 1 FROM detalle_movimiento WHERE id_evidencia=?
                      UNION ALL SELECT 1 FROM destino_final WHERE id_dispositivo=?""",
                   (id_evidencia, row["id_dispositivo"]))
    if cursor.fetchone():
        raise HTTPException(409, "La evidencia forma parte de un expediente de custodia.")
    s3_key = row["s3_key"]
    bucket_name = os.getenv("S3_BUCKET_NAME", settings.S3_BUCKET_NAME)
    region = os.getenv("AWS_REGION", settings.AWS_REGION)
    if _is_local_storage():
        root = _local_storage_root().resolve()
        target = (root / s3_key).resolve()
        if not target.is_relative_to(root):
            raise HTTPException(status_code=400, detail="Ruta de evidencia no válida")
        if target.exists():
            target.unlink()
    elif bucket_name:
        try:
            boto3.client("s3", region_name=region).delete_object(Bucket=bucket_name, Key=s3_key)
        except ClientError as exc:
            raise HTTPException(status_code=502, detail="No se pudo eliminar el objeto en S3") from exc

    cursor.execute("DELETE FROM evidencia WHERE id_evidencia = ?", (id_evidencia,))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


app.include_router(router)


@app.get("/health", response_model=HealthResponse, tags=["Sistema"])
@app.get("/api/v1/evidences/health", response_model=HealthResponse, include_in_schema=False)
def health_check():
    db_ok = check_db_health()
    return HealthResponse(
        status="healthy" if db_ok else "degraded",
        service="evidences-service",
        environment=settings.ENVIRONMENT,
        database="connected" if db_ok else "unavailable",
    )
