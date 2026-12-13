"""Validation of original bytes, including evidence imported before v005."""
import hashlib
import io
from contextlib import closing
from pathlib import Path

LIMIT = 5 * 1024 * 1024
MIMES = {"image/jpeg": "JPEG", "image/png": "PNG", "image/webp": "WEBP"}


def readable(data, mime):
    from PIL import Image
    if mime not in MIMES or not 0 < len(data) <= LIMIT:
        return False
    try:
        with Image.open(io.BytesIO(data), formats=[MIMES[mime]]) as image:
            if image.width * image.height > 25000000 or getattr(image, "is_animated", False):
                return False
            image.verify()
        with Image.open(io.BytesIO(data), formats=[MIMES[mime]]) as image:
            image.load()
        return True
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        return False


def available(cursor, device, settings):
    from botocore.exceptions import ClientError
    cursor.execute("""SELECT s3_key,formato_mime,hash_sha256 FROM evidencia
                      WHERE id_dispositivo=? ORDER BY id_evidencia DESC""", (device,))
    for row in cursor.fetchall():
        if row["formato_mime"] not in MIMES:
            continue
        key = row["s3_key"]
        try:
            if settings.STORAGE_MODE.lower() == "local":
                root = Path(settings.LOCAL_STORAGE_DIR).resolve()
                target = (root / key).resolve()
                if not target.is_relative_to(root):
                    continue
                stream = target.open("rb")
            else:
                import boto3
                stream = boto3.client("s3", region_name=settings.AWS_REGION).get_object(
                    Bucket=settings.S3_BUCKET_NAME, Key=key, Range=f"bytes=0-{LIMIT}")["Body"]
            with closing(stream):
                data = stream.read(LIMIT + 1)
            if hashlib.sha256(data).hexdigest() == row["hash_sha256"] and readable(data, row["formato_mime"]):
                return True
        except FileNotFoundError:
            continue
        except ClientError as exc:
            if exc.response["Error"]["Code"] not in ("NoSuchKey", "404", "InvalidRange"):
                raise
    return False
