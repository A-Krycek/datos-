import os
import sys
import threading
import time
from collections import defaultdict, deque
from pathlib import Path
from typing import List

from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm

root_path = Path(__file__).resolve().parents[3]
if str(root_path) not in sys.path:
    sys.path.insert(0, str(root_path))

from microservices.shared.config import load_settings  # noqa: E402
from microservices.shared.database import check_db_health, get_db  # noqa: E402
from microservices.shared.observability import attach_observability  # noqa: E402
from microservices.shared.schemas import (  # noqa: E402
    HealthResponse,
    Token,
    TokenVerifyResponse,
    UserResponse,
)
from microservices.shared.security import (  # noqa: E402
    RoleChecker,
    create_access_token,
    get_current_user,
    verify_password,
    get_password_hash,
)

settings = load_settings("auth-service", 8001)
_is_prod = settings.ENVIRONMENT.lower() == "production"
_login_attempts: dict[tuple[str, str], deque[float]] = defaultdict(deque)
_login_lock = threading.Lock()


def _login_limits() -> tuple[int, int]:
    max_attempts = max(1, int(os.getenv("LOGIN_MAX_FAILED_ATTEMPTS", "5")))
    window_sec = max(1, int(os.getenv("LOGIN_WINDOW_SECONDS", "60")))
    return max_attempts, window_sec


def _prune_attempts(key: tuple[str, str], now: float, window_sec: int) -> deque[float]:
    attempts = _login_attempts[key]
    cutoff = now - window_sec
    while attempts and attempts[0] <= cutoff:
        attempts.popleft()
    return attempts


app = FastAPI(
    title="EcoRAEE Auth & RBAC Service",
    description="Microservicio de identidad, emisión/validación JWT y control de acceso por roles.",
    version="3.0.0",
    docs_url=None if _is_prod else "/api/v1/auth/docs",
    openapi_url=None if _is_prod else "/api/v1/auth/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
)
attach_observability(app, "auth-service")

router = APIRouter(prefix=f"{settings.API_V1_STR}/auth", tags=["Autenticación y RBAC"])


@router.post("/login", response_model=Token)
def login_for_access_token(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db=Depends(get_db),
):
    """Autentica al usuario y emite un JWT firmado con rol institucional."""
    client_ip = request.client.host if request.client else "unknown"
    rate_key = (client_ip, form_data.username.strip().lower())
    max_attempts, window_sec = _login_limits()
    now = time.monotonic()

    with _login_lock:
        attempts = _prune_attempts(rate_key, now, window_sec)
        if len(attempts) >= max_attempts:
            retry_after = max(1, int(window_sec - (now - attempts[0])))
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Demasiados intentos fallidos. Espera antes de reintentar.",
                headers={"Retry-After": str(retry_after)},
            )

    cursor = db.cursor()
    cursor.execute("SELECT * FROM usuario WHERE username = ?", (form_data.username,))
    user = cursor.fetchone()

    if not user or not verify_password(form_data.password, user["password_hash"]):
        with _login_lock:
            _prune_attempts(rate_key, time.monotonic(), window_sec).append(time.monotonic())
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Nombre de usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user["activo"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario inactivo en el sistema",
        )

    with _login_lock:
        _login_attempts.pop(rate_key, None)

    role_code = user["role"] if "role" in user.keys() else "ROL_OPERADOR"
    access_token = create_access_token(
        data={"sub": user["username"], "role": role_code, "user_id": user["id_usuario"], "version": user["version_sesion"]}
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "username": user["username"],
        "role": role_code,
    }


class Profile(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    nombres: str = Field(min_length=1, max_length=100)
    apellidos: str = Field(min_length=1, max_length=100)
    correo: EmailStr
    telefono: str = Field(pattern=r"^\+?[0-9]{7,15}$")
    direccion: str = Field(min_length=1, max_length=250)


class PasswordChange(BaseModel):
    actual: SecretStr
    nueva: SecretStr


@router.get("/me")
def get_user_profile(current_user: dict = Depends(get_current_user), db=Depends(get_db)):
    cur = db.cursor()
    cur.execute("""SELECT id_usuario,username,role,activo,nombres,apellidos,correo,telefono,direccion
                   FROM usuario WHERE id_usuario=?""", (current_user["user_id"],))
    return dict(cur.fetchone())


@router.post("/me")
def update_profile(profile: Profile, user=Depends(get_current_user), db=Depends(get_db)):
    db.cursor().execute("""UPDATE usuario SET nombres=?,apellidos=?,correo=?,telefono=?,direccion=?
                           WHERE id_usuario=?""", (profile.nombres, profile.apellidos, profile.correo,
                                                    profile.telefono, profile.direccion, user["user_id"]))
    db.commit()
    return profile


@router.post("/password")
def change_password(change: PasswordChange, user=Depends(get_current_user), db=Depends(get_db)):
    current, new = change.actual.get_secret_value(), change.nueva.get_secret_value()
    cur = db.cursor()
    cur.execute("SELECT password_hash FROM usuario WHERE id_usuario=?", (user["user_id"],))
    previous = cur.fetchone()["password_hash"]
    if not verify_password(current, previous):
        raise HTTPException(400, "La contraseña actual es incorrecta.")
    if new == current or len(new.strip()) < 12 or len(new.encode()) > 72:
        raise HTTPException(422, "Usa otra contraseña de al menos 12 caracteres y hasta 72 bytes.")
    cur.execute("""UPDATE usuario SET password_hash=?,version_sesion=version_sesion+1
                   WHERE id_usuario=? AND password_hash=? RETURNING id_usuario""",
                (get_password_hash(new), user["user_id"], previous))
    if not cur.fetchone():
        raise HTTPException(409, "El usuario cambió. Vuelve a iniciar sesión.")
    db.commit()
    return {"ok": True}


@router.post("/logout")
def logout_current_session(user: dict = Depends(get_current_user), db=Depends(get_db)):
    """Revoca inmediatamente los tokens JWT emitidos para el usuario actual."""
    db.cursor().execute("UPDATE usuario SET version_sesion = version_sesion + 1 WHERE id_usuario = ?", (user["user_id"],))
    db.commit()
    return {"ok": True, "message": "Sesión cerrada y token revocado."}


@router.post("/verify", response_model=TokenVerifyResponse)
def verify_token_endpoint(current_user: dict = Depends(get_current_user)):
    """Endpoint interno/público para introspección de JWT entre microservicios."""
    return {
        "valid": True,
        "user_id": current_user["user_id"],
        "username": current_user["username"],
        "role": current_user["role"],
    }


@router.get("/users", response_model=List[UserResponse])
def list_users(
    db=Depends(get_db),
    _admin: dict = Depends(RoleChecker(["ROL_ADMIN"])),
):
    """Lista usuarios registrados (restringido a ROL_ADMIN por mínimo privilegio)."""
    cursor = db.cursor()
    cursor.execute("SELECT id_usuario, username, role, activo FROM usuario ORDER BY id_usuario ASC")
    rows = cursor.fetchall()
    return [
        {
            "id_usuario": r["id_usuario"],
            "username": r["username"],
            "role": r["role"],
            "activo": bool(r["activo"]),
        }
        for r in rows
    ]


app.include_router(router)


@app.get("/health", response_model=HealthResponse, tags=["Sistema"])
@app.get("/api/v1/auth/health", response_model=HealthResponse, include_in_schema=False)
def health_check():
    db_ok = check_db_health()
    return HealthResponse(
        status="healthy" if db_ok else "degraded",
        service="auth-service",
        environment=settings.ENVIRONMENT,
        database="connected" if db_ok else "unavailable",
    )
