import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

root_path = Path(__file__).resolve().parent.parent.parent
if str(root_path) not in sys.path:
    sys.path.insert(0, str(root_path))

from backend.app.config import settings  # noqa: E402
from backend.app.database import init_db  # noqa: E402
from backend.app.routers import auth, devices, network, evidences  # noqa: E402


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Inicializa el esquema antes de aceptar trafico y no oculta fallos."""
    init_db()
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="API REST de EcoRAEE Cloud para gestion y trazabilidad de RAEE.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(devices.router, prefix=settings.API_V1_STR)
app.include_router(network.router, prefix=settings.API_V1_STR)
app.include_router(evidences.router, prefix=settings.API_V1_STR)


@app.get("/", tags=["Sistema"])
def root():
    return {
        "sistema": "EcoRAEE Cloud API - UIDE / ASU",
        "version": "1.0.0",
        "estado": "OPERATIVO",
        "app_frontend": "/app",
        "documentacion": "/docs",
        "entorno": settings.ENVIRONMENT,
    }


@app.get("/health", tags=["Sistema"])
def health_check():
    return {"status": "healthy"}


vanilla_frontend_dir = root_path.parents[1] / "produccion" / "frontend" / "vanilla"
if vanilla_frontend_dir.exists():
    app.mount("/app", StaticFiles(directory=str(vanilla_frontend_dir), html=True), name="frontend_app")
