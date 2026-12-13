import os
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from microservices.shared.database import get_db
from jose import JWTError, jwt
from passlib.context import CryptContext


API_V1_STR = "/api/v1"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "480"))

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{API_V1_STR}/auth/login")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def _get_secret_key() -> str:
    from microservices.shared.config import load_settings
    return load_settings().SECRET_KEY


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica hashes bcrypt con salt adaptativo."""
    try:
        return len(plain_password.encode()) <= 72 and pwd_context.verify(plain_password, hashed_password)
    except (ValueError, TypeError):
        return False


def get_password_hash(password: str) -> str:
    """Genera un hash bcrypt con salt aleatorio."""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, _get_secret_key(), algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudieron validar las credenciales de autenticación",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, _get_secret_key(), algorithms=[ALGORITHM])
        username = payload.get("sub")
        role = payload.get("role")
        user_id = payload.get("user_id")
        if not username or not role or user_id is None:
            raise credentials_exception
        return {"user_id": user_id, "username": username, "role": role, "exp": payload.get("exp"), "version": payload.get("version", 0)}
    except JWTError as exc:
        raise credentials_exception from exc


def get_current_user(token: str = Depends(oauth2_scheme), db=Depends(get_db)) -> dict:
    decoded = decode_token(token)
    cur = db.cursor()
    cur.execute("SELECT version_sesion,activo FROM usuario WHERE id_usuario=?", (decoded["user_id"],))
    user = cur.fetchone()
    if not user or not user["activo"] or user["version_sesion"] != decoded["version"]:
        raise HTTPException(401, "La sesión caducó. Inicia sesión de nuevo.")
    return {"user_id": decoded["user_id"], "username": decoded["username"], "role": decoded["role"]}


class RoleChecker:
    """Validador RBAC basado en el principio de mínimo privilegio."""

    def __init__(self, allowed_roles: List[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: dict = Depends(get_current_user)) -> dict:
        if current_user["role"] not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Acceso denegado: se requiere uno de {self.allowed_roles}.",
            )
        return current_user


def build_forward_headers(request: Request) -> Dict[str, str]:
    """Construye cabeceras de trazabilidad y autorización para llamadas entre microservicios."""
    headers: Dict[str, str] = {}
    auth_header = request.headers.get("Authorization")
    if auth_header:
        headers["Authorization"] = auth_header
    request_id = getattr(request.state, "request_id", None) or request.headers.get("X-Request-ID")
    if request_id:
        headers["X-Request-ID"] = request_id
    return headers
