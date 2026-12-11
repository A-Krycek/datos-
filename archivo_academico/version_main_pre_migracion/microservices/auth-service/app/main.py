import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm

root_path = Path(__file__).resolve().parents[3]
if str(root_path) not in sys.path:
    sys.path.insert(0, str(root_path))

from microservices.shared.config import load_settings  # noqa: E402
from microservices.shared.database import check_db_health, get_db, init_db  # noqa: E402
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
)

settings = load_settings("auth-service", 8001)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="EcoRAEE Auth & RBAC Service",
    description="Microservicio de identidad, emisión/validación JWT y control de acceso por roles.",
    version="3.0.0",
    docs_url="/api/v1/auth/docs",
    openapi_url="/api/v1/auth/openapi.json",
    lifespan=lifespan,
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
    form_data: OAuth2PasswordRequestForm = Depends(),
    db=Depends(get_db),
):
    """Autentica al usuario y emite un JWT firmado con rol institucional."""
    cursor = db.cursor()
    cursor.execute("SELECT * FROM usuario WHERE username = ?", (form_data.username,))
    user = cursor.fetchone()

    if not user or not verify_password(form_data.password, user["password_hash"]):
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

    role_code = user["role"] if "role" in user.keys() else "ROL_OPERADOR"
    access_token = create_access_token(
        data={"sub": user["username"], "role": role_code, "user_id": user["id_usuario"]}
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "username": user["username"],
        "role": role_code,
    }


@router.get("/me", response_model=UserResponse)
def get_user_profile(current_user: dict = Depends(get_current_user)):
    """Retorna la identidad y el rol activo del usuario autenticado."""
    return {
        "id_usuario": current_user["user_id"],
        "username": current_user["username"],
        "role": current_user["role"],
        "activo": True,
    }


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
