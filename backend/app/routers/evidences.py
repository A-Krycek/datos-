import hashlib
import io
import re
from pathlib import Path, PurePosixPath
from uuid import uuid4

import boto3
from botocore.exceptions import ClientError
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

try:
    from backend.app.config import settings
    from backend.app.database import get_db
    from backend.app.security import RoleChecker
except ImportError:
    from app.config import settings
    from app.database import get_db
    from app.security import RoleChecker


router = APIRouter(prefix="/evidences", tags=["Evidencias Digitales S3"])
MAX_FILE_SIZE = 5 * 1024 * 1024
ALLOWED_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "application/pdf": ".pdf",
}


def _safe_qr(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", value)[:80]


def _extension(filename: str | None, content_type: str) -> str:
    suffix = PurePosixPath(filename or "").suffix.lower()
    expected = ALLOWED_TYPES[content_type]
    if suffix not in {expected, ".jpeg" if expected == ".jpg" else expected}:
        raise HTTPException(status_code=415, detail="La extension no coincide con el MIME permitido")
    return expected


@router.post("/upload/{codigo_qr}")
async def subir_evidencia_s3(
    codigo_qr: str,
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
        raise HTTPException(status_code=400, detail="El archivo esta vacio")
    if len(payload) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="El archivo supera el limite de 5 MB")

    cursor = db.cursor()
    cursor.execute("SELECT id_dispositivo FROM dispositivo WHERE codigo_qr = ?", (codigo_qr,))
    device = cursor.fetchone()
    if not device:
        raise HTTPException(status_code=404, detail="Dispositivo no encontrado")
    device_id = device["id_dispositivo"] if isinstance(device, dict) else device[0]

    file_hash = hashlib.sha256(payload).hexdigest()
    file_key = f"evidencias/{_safe_qr(codigo_qr).strip('.') or 'equipo'}/{uuid4().hex}{extension}"
    local = not settings.S3_BUCKET_NAME
    path = Path(settings.LOCAL_STORAGE_DIR) / file_key
    s3 = None if local else boto3.client("s3", region_name=settings.AWS_REGION)
    try:
        if local:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
            url = f"/api/v1/evidences/local/{file_key}"
        else:
            s3.upload_fileobj(io.BytesIO(payload), settings.S3_BUCKET_NAME, file_key,
                              ExtraArgs={"ContentType": content_type, "Metadata": {"sha256": file_hash}})
            url = s3.generate_presigned_url("get_object", Params={"Bucket": settings.S3_BUCKET_NAME, "Key": file_key}, ExpiresIn=3600)
        cursor.execute(
            """INSERT INTO evidencia
               (id_dispositivo, id_usuario, s3_key, nombre_archivo_original,
                formato_mime, peso_bytes, hash_sha256)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (device_id, current_user["user_id"], file_key, file.filename or "evidencia", content_type, len(payload), file_hash),
        )
        db.commit()
        return {
            "status": "success",
            "codigo_qr": codigo_qr,
            "bucket": settings.S3_BUCKET_NAME,
            "s3_key": file_key,
            "url_segura": url,
            "file_url": url,
            "is_local": local,
            "hash_sha256": file_hash,
            "peso_bytes": len(payload),
        }
    except ClientError as exc:
        try:
            s3.delete_object(Bucket=settings.S3_BUCKET_NAME, Key=file_key)
        except ClientError:
            pass
        raise HTTPException(status_code=502, detail="No se pudo guardar la evidencia en S3") from exc
    except Exception as exc:
        if local:
            path.unlink(missing_ok=True)
        else:
            try:
                s3.delete_object(Bucket=settings.S3_BUCKET_NAME, Key=file_key)
            except ClientError:
                pass
        raise HTTPException(status_code=500, detail="No se pudo registrar la evidencia") from exc


@router.get("/local/{file_key:path}")
def read_local_evidence(file_key: str, db=Depends(get_db),
                        _user=Depends(RoleChecker(["ROL_ADMIN", "ROL_OPERADOR", "ROL_TECNICO", "ROL_LOGISTICA", "ROL_AUDITOR"]))):
    root = Path(settings.LOCAL_STORAGE_DIR).resolve()
    path = (root / file_key).resolve()
    if settings.S3_BUCKET_NAME or not path.is_relative_to(root) or not path.is_file():
        raise HTTPException(404, "Evidencia no disponible")
    cursor = db.cursor()
    cursor.execute("SELECT formato_mime FROM evidencia WHERE s3_key = ?", (file_key,))
    row = cursor.fetchone()
    if not row:
        raise HTTPException(404, "Evidencia no disponible")
    return FileResponse(path, media_type=row["formato_mime"], headers={"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"})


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
    s3 = boto3.client("s3", region_name=settings.AWS_REGION) if settings.S3_BUCKET_NAME else None
    evidencias = []
    for row in rows:
        item = dict(row)
        url = (s3.generate_presigned_url("get_object", Params={"Bucket": settings.S3_BUCKET_NAME, "Key": item["s3_key"]}, ExpiresIn=3600)
               if s3 else f"/api/v1/evidences/local/{item['s3_key']}")
        evidencias.append({
            "is_local": s3 is None,
            "nombre": item["nombre_archivo_original"],
            "s3_key": item["s3_key"],
            "tamano_bytes": item["peso_bytes"],
            "ultima_modificacion": item["fecha_subida"],
            "url_visualizacion": url,
            "file_url": url,
            "file_name": item["nombre_archivo_original"],
        })
    return {"codigo_qr": codigo_qr, "total_evidencias": len(evidencias), "evidencias": evidencias}
