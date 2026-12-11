import importlib.util
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

root_path = Path(__file__).resolve().parents[3]
if str(root_path) not in sys.path:
    sys.path.insert(0, str(root_path))

from microservices.shared.config import load_settings  # noqa: E402
from microservices.shared.database import check_db_health, get_db, init_db  # noqa: E402
from microservices.shared.observability import attach_observability  # noqa: E402
from microservices.shared.schemas import (  # noqa: E402
    AristaInfo,
    HealthResponse,
    NetworkOptimizationResponse,
    NetworkSummaryResponse,
)
from microservices.shared.security import get_current_user  # noqa: E402


def _load_edmonds_karp():
    module_path = Path(__file__).resolve().parent / "edmonds_karp.py"
    spec = importlib.util.spec_from_file_location("ecoraee_edmonds_karp", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module.EdmondsKarpFlowNetwork


EdmondsKarpFlowNetwork = _load_edmonds_karp()
settings = load_settings("network-service", 8004)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="EcoRAEE Network Optimization Service",
    description="Microservicio de optimización logística mediante algoritmo Edmonds-Karp y Corte Mínimo.",
    version="3.0.0",
    docs_url="/api/v1/network/docs",
    openapi_url="/api/v1/network/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
)
attach_observability(app, "network-service")

router = APIRouter(prefix=f"{settings.API_V1_STR}/network", tags=["Optimización Matemática y Flujo Logístico"])


def _build_network_from_db_or_default(escenario: str, db) -> EdmondsKarpFlowNetwork:
    net = EdmondsKarpFlowNetwork()
    try:
        cursor = db.cursor()
        cursor.execute("SELECT * FROM arista_red WHERE activa = 1")
        aristas = cursor.fetchall()
    except Exception:
        aristas = []

    if aristas:
        net.add_edge("SUPER_FUENTE", "CAMPUS_MATRIZ", 5000.0)
        net.add_edge("SUPER_FUENTE", "CAMPUS_GRANADOS", 1500.0)
        for row in aristas:
            item = dict(row)
            origen = item.get("codigo_origen") or f"N_{item.get('id_nodo_origen', 'UNK')}"
            destino = item.get("codigo_destino") or f"N_{item.get('id_nodo_destino', 'UNK')}"
            capacidad = float(item.get("capacidad_max_kg", 0.0))
            if escenario == "CONTINGENCIA" and "MATRIZ" in origen and "RECICLAJE" in destino:
                capacidad = 400.0
            net.add_edge(origen, destino, capacidad)
        net.add_edge("N_GESTOR_RECICLAJE", "SUPER_SUMIDERO", 10000.0)
        net.add_edge("N_FUNDACION_SOCIAL", "SUPER_SUMIDERO", 1000.0)
        return net

    net.add_edge("SUPER_FUENTE", "CAMPUS_MATRIZ", 5000.0)
    net.add_edge("SUPER_FUENTE", "CAMPUS_GRANADOS", 1500.0)
    net.add_edge("CAMPUS_MATRIZ", "TALLER_LAB300", 1200.0)
    net.add_edge("CAMPUS_GRANADOS", "TALLER_LAB300", 800.0)
    cap_directa = 1500.0 if escenario == "BASE" else 400.0
    net.add_edge("CAMPUS_MATRIZ", "GESTOR_RECICLAJE", cap_directa)
    net.add_edge("TALLER_LAB300", "GESTOR_RECICLAJE", 1000.0)
    net.add_edge("TALLER_LAB300", "FUNDACION_SOCIAL", 600.0)
    net.add_edge("GESTOR_RECICLAJE", "SUPER_SUMIDERO", 10000.0)
    net.add_edge("FUNDACION_SOCIAL", "SUPER_SUMIDERO", 1000.0)
    return net


def _solve_scenario(escenario: str, db) -> NetworkOptimizationResponse:
    net = _build_network_from_db_or_default(escenario, db)
    max_flow, _ = net.compute_max_flow("SUPER_FUENTE", "SUPER_SUMIDERO")
    set_s, set_t, cut_edges = net.compute_min_cut("SUPER_FUENTE")

    detalle_aristas = []
    aristas_criticas = []
    cap_corte = 0.0

    for u in sorted(net.nodes):
        for v in sorted(net.adj.get(u, [])):
            if net.capacity[u][v] > 0:
                flujo = net.flow[u][v]
                cap = net.capacity[u][v]
                sat = abs(flujo - cap) < 1e-9 and cap > 0
                detalle_aristas.append(
                    AristaInfo(
                        origen=u,
                        destino=v,
                        capacidad_kg=cap,
                        flujo_asignado_kg=flujo,
                        saturada=sat,
                    )
                )

    for u, v, cap in cut_edges:
        aristas_criticas.append(f"{u} -> {v} (Capacidad: {cap:.1f} kg)")
        cap_corte += cap

    if escenario == "BASE":
        msg = (
            f"Operación normal balanceada. Flujo máximo: {max_flow:.2f} kg/sem. "
            "El cuello de botella principal reside en la capacidad de salida del Taller Técnico (1600 kg)."
        )
    else:
        msg = (
            f"ALERTA CONTINGENCIA: Capacidad reducida a {max_flow:.2f} kg/sem (-35.5%). "
            "La arista Matriz -> Reciclador está estrangulada a 400 kg. "
            "Se recomienda habilitar fletes auxiliares nocturnos."
        )

    return NetworkOptimizationResponse(
        escenario=escenario,
        flujo_maximo_total_kg=max_flow,
        corte_minimo_capacidad_kg=cap_corte,
        particion_s_fuente=sorted(list(set_s)),
        particion_t_sumidero=sorted(list(set_t)),
        aristas_criticas_cuello_botella=aristas_criticas,
        detalle_aristas=detalle_aristas,
        mensaje_decision=msg,
    )


@router.get("/optimize-flow", response_model=NetworkOptimizationResponse)
def optimizar_flujo_red(
    escenario: Literal["BASE", "CONTINGENCIA"] = Query("BASE", description="Escenario de simulación"),
    db=Depends(get_db),
    _current_user: dict = Depends(get_current_user),
):
    """Calcula flujo máximo y corte mínimo en la red logística de RAEE."""
    return _solve_scenario(escenario, db)


@router.get("/capacity-summary", response_model=NetworkSummaryResponse)
def resumen_capacidad_red(
    db=Depends(get_db),
    _current_user: dict = Depends(get_current_user),
):
    """Resumen compacto consumido por devices-service y el dashboard ejecutivo."""
    base = _solve_scenario("BASE", db)
    contingencia = _solve_scenario("CONTINGENCIA", db)
    impacto = (
        round(((base.flujo_maximo_total_kg - contingencia.flujo_maximo_total_kg) / base.flujo_maximo_total_kg) * 100, 1)
        if base.flujo_maximo_total_kg > 0
        else 0.0
    )
    return NetworkSummaryResponse(
        flujo_maximo_base_kg=base.flujo_maximo_total_kg,
        flujo_maximo_contingencia_kg=contingencia.flujo_maximo_total_kg,
        impacto_contingencia_pct=impacto,
        aristas_criticas_base=base.aristas_criticas_cuello_botella,
    )


app.include_router(router)


@app.get("/health", response_model=HealthResponse, tags=["Sistema"])
@app.get("/api/v1/network/health", response_model=HealthResponse, include_in_schema=False)
def health_check():
    db_ok = check_db_health()
    return HealthResponse(
        status="healthy" if db_ok else "degraded",
        service="network-service",
        environment=settings.ENVIRONMENT,
        database="connected" if db_ok else "unavailable",
    )
