import importlib.util
import sys
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

root_path = Path(__file__).resolve().parents[3]
if str(root_path) not in sys.path:
    sys.path.insert(0, str(root_path))

from microservices.shared.config import load_settings  # noqa: E402
from microservices.shared.database import check_db_health, get_db  # noqa: E402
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
_is_prod = settings.ENVIRONMENT.lower() == "production"


app = FastAPI(
    title="EcoRAEE Network Optimization Service",
    description="Microservicio de optimización logística mediante algoritmo Edmonds-Karp y Corte Mínimo.",
    version="3.0.0",
    docs_url=None if _is_prod else "/api/v1/network/docs",
    openapi_url=None if _is_prod else "/api/v1/network/openapi.json",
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


def _load_edges(db):
    cursor = db.cursor()
    cursor.execute("""
        SELECT codigo_origen, codigo_destino, capacidad_max_kg, limite_contingencia_kg, es_ejemplo
        FROM arista_red WHERE activa = 1 ORDER BY codigo_origen, codigo_destino
    """)
    edges = cursor.fetchall()
    if not edges:
        raise HTTPException(503, "La red no tiene rutas activas. Revisar arista_red.")
    return edges


def _solve_scenario(escenario: str, edges) -> NetworkOptimizationResponse:
    net = EdmondsKarpFlowNetwork()
    demo = any(row["es_ejemplo"] for row in edges)
    for row in edges:
        cap = float(row["capacidad_max_kg"])
        limit = row["limite_contingencia_kg"]
        if escenario == "CONTINGENCIA" and limit is not None:
            cap = min(cap, float(limit))
        net.add_edge(row["codigo_origen"], row["codigo_destino"], cap)
    if not {"SUPER_FUENTE", "SUPER_SUMIDERO"} <= net.nodes:
        raise HTTPException(503, "Falta la fuente o el sumidero de la red.")
    max_flow, _ = net.compute_max_flow("SUPER_FUENTE", "SUPER_SUMIDERO")
    set_s, set_t, cut_edges = net.compute_min_cut("SUPER_FUENTE")

    detalle_aristas = []
    aristas_criticas = []
    cap_corte = 0.0

    for u in sorted(net.nodes):
        for v in sorted(net.adj.get(u, [])):
            if net.capacity[u][v] > 0:
                flujo = max(0.0, net.flow[u][v])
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

    for u, v, cap in sorted(cut_edges):
        aristas_criticas.append(f"{u} -> {v} (Capacidad: {cap:.1f} kg)")
        cap_corte += cap

    msg = (
        f"Flujo máximo de {max_flow:.2f} kg/semana. "
        f"El corte mínimo suma {cap_corte:.2f} kg/semana."
        if max_flow else "No hay un camino con capacidad disponible entre la fuente y el sumidero."
    )
    return NetworkOptimizationResponse(
        origen_datos="arista_red (incluye datos de ejemplo)" if demo else "arista_red",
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
    return _solve_scenario(escenario, _load_edges(db))


@router.get("/capacity-summary", response_model=NetworkSummaryResponse)
def resumen_capacidad_red(
    db=Depends(get_db),
    _current_user: dict = Depends(get_current_user),
):
    """Resumen compacto consumido por devices-service y el dashboard ejecutivo."""
    edges = _load_edges(db)
    base = _solve_scenario("BASE", edges)
    contingencia = _solve_scenario("CONTINGENCIA", edges)
    impacto = (
        round(((base.flujo_maximo_total_kg - contingencia.flujo_maximo_total_kg) / base.flujo_maximo_total_kg) * 100, 1)
        if base.flujo_maximo_total_kg > 0
        else 0.0
    )
    return NetworkSummaryResponse(
        origen_datos=base.origen_datos,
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
