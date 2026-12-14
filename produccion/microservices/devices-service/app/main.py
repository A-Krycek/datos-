from datetime import date, datetime, timedelta, timezone
import os
import sys
from pathlib import Path
from typing import Dict, List, Literal, Optional, Union
from urllib.parse import quote
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import httpx
from fastapi import Body, APIRouter, Depends, FastAPI, HTTPException, Path as ApiPath, Query, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware

root_path = Path(__file__).resolve().parents[3]
if str(root_path) not in sys.path:
    sys.path.insert(0, str(root_path))

from microservices.shared import custody  # noqa: E402
from microservices.shared.config import load_settings  # noqa: E402
from microservices.shared.database import check_db_health, get_db  # noqa: E402
from microservices.shared.events import EventPublisher  # noqa: E402
from microservices.shared.observability import attach_observability  # noqa: E402
from microservices.shared.schemas import (  # noqa: E402
    BajaDispositivoRequest,
    CambioEstadoRequest,
    CentroResponse,
    DestinoFinalCreate,
    DispositivoCreate,
    DispositivoPage,
    DispositivoResponse,
    DispositivoUpdate,
    EvaluacionCreate,
    FullDossierResponse,
    HealthResponse,
    HistorialTrazabilidadResponse,
    LoteCreate,
    LoteResponse,
    StatsDashboardResponse,
)
from microservices.shared.security import RoleChecker, build_forward_headers, get_current_user  # noqa: E402

settings = load_settings("devices-service", 8002)
_is_prod = settings.ENVIRONMENT.lower() == "production"
event_publisher = EventPublisher("devices-service")

try:
    BUSINESS_TZ = ZoneInfo("America/Guayaquil")
except ZoneInfoNotFoundError:
    BUSINESS_TZ = timezone(timedelta(hours=-5))


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def _business_date(value=None) -> date:
    if value is None:
        return _now_utc().astimezone(BUSINESS_TZ).date()
    dt = value if isinstance(value, datetime) else datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(BUSINESS_TZ).date()


app = FastAPI(
    title="EcoRAEE Devices & Traceability Service",
    description="Microservicio núcleo de dispositivos RAEE, lotes, centros, evaluaciones y trazabilidad inmutable.",
    version="3.0.0",
    docs_url=None if _is_prod else "/api/v1/devices/docs",
    openapi_url=None if _is_prod else "/api/v1/devices/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
)
attach_observability(app, "devices-service")

router = APIRouter(prefix=f"{settings.API_V1_STR}/devices", tags=["Gestión de Dispositivos y Trazabilidad"])


router.include_router(custody.router)


def _obtener_dispositivo_completo(cursor, id_dispositivo: int):
    cursor.execute("SELECT * FROM dispositivo WHERE id_dispositivo = ?", (id_dispositivo,))
    row = cursor.fetchone()
    if not row:
        return None
    disp = dict(row)
    cursor.execute(
        "SELECT * FROM historial_estado WHERE id_dispositivo = ? ORDER BY numero_secuencia ASC",
        (id_dispositivo,),
    )
    disp["historial"] = [dict(h) for h in cursor.fetchall()]
    disp["activo"] = True if ("activo" not in disp or disp["activo"] is None) else bool(disp["activo"])
    cursor.execute("SELECT * FROM evaluacion_tecnica WHERE id_dispositivo=? ORDER BY id_evaluacion DESC LIMIT 1",
                   (id_dispositivo,))
    evaluation = cursor.fetchone()
    disp["evaluacion"] = dict(evaluation) if evaluation else None
    cursor.execute("SELECT * FROM destino_final WHERE id_dispositivo=? ORDER BY id_destino DESC LIMIT 1",
                   (id_dispositivo,))
    destination = cursor.fetchone()
    disp["destino"] = dict(destination) if destination else None
    cursor.execute("SELECT 1 FROM evidencia WHERE id_dispositivo=? AND formato_mime IN ('image/png','image/jpeg','image/webp') LIMIT 1",
                   (id_dispositivo,))
    disp["tiene_foto"] = cursor.fetchone() is not None
    disp["en_transito"] = custody.pending(cursor, id_dispositivo)
    return disp


def _resolver_id_dispositivo(cursor, identifier: str) -> Optional[int]:
    # A numeric QR is still a QR. /id/{id} remains unambiguous for database keys.
    cursor.execute("SELECT id_dispositivo FROM dispositivo WHERE codigo_qr = ?", (identifier,))
    row = cursor.fetchone()
    if not row and identifier.isascii() and identifier.isdigit() and len(identifier) <= 10:
        cursor.execute("SELECT id_dispositivo FROM dispositivo WHERE id_dispositivo = ?", (int(identifier),))
        row = cursor.fetchone()
    if row:
        return row["id_dispositivo"] if isinstance(row, dict) else row[0]
    return None


@router.get("/reports/{qr}")
def compliance_report(qr: str, user=Depends(RoleChecker(["ROL_ADMIN", "ROL_AUDITOR", "ROL_LOGISTICA"]))):
    """Use the task role to sign this read, never send AWS credentials to the browser."""
    from urllib.parse import quote
    import boto3
    from botocore.auth import SigV4Auth
    from botocore.awsrequest import AWSRequest

    base = os.getenv("REPORT_API_URL", "").rstrip("/")
    if not base or not base.startswith("https://"):
        raise HTTPException(503, "Informe AWS sin configurar.")
    if qr in {".", ".."} or "/" in qr:
        raise HTTPException(422, "QR no válido.")
    url = base + "/api/v1/serverless/compliance-report/" + quote(qr, safe="")
    request = AWSRequest(method="GET", url=url)
    session = boto3.Session()
    SigV4Auth(session.get_credentials().get_frozen_credentials(), "execute-api", os.environ["AWS_REGION"]).add_auth(request)
    try:
        result = httpx.get(url, headers=dict(request.headers), timeout=8)
        result.raise_for_status()
        return result.json()
    except (ValueError, httpx.HTTPError):
        raise HTTPException(502, "Informe no disponible.") from None


@router.get("/stats/dashboard", response_model=StatsDashboardResponse)
def obtener_metricas_dashboard(
    db=Depends(get_db),
    _current_user: dict = Depends(get_current_user),
):
    """Retorna métricas consolidadas del dashboard ejecutivo."""
    cursor = db.cursor()
    cursor.execute("""SELECT d.peso_kg, d.categoria,
        (SELECT h.id_estado FROM historial_estado h WHERE h.id_dispositivo=d.id_dispositivo
         ORDER BY numero_secuencia DESC, id_historial DESC LIMIT 1) AS estado,
        (SELECT f.id_tipo_destino FROM destino_final f WHERE f.id_dispositivo=d.id_dispositivo
         ORDER BY id_destino DESC LIMIT 1) AS destino
        FROM dispositivo d WHERE d.activo=1""")
    rows = cursor.fetchall()
    cursor.execute("SELECT COUNT(*) AS total FROM lote")
    states, categories = {}, {}
    for row in rows:
        state = custody.STATES[row["estado"] or 0]
        category = row["categoria"] or "Sin categoría"
        states[state] = states.get(state, 0) + 1
        categories[category] = categories.get(category, 0) + 1
    total = len(rows)

    def rate(kind):
        return round(100 * sum(r["destino"] == kind for r in rows) / total, 1) if total else 0.0

    return StatsDashboardResponse(
        total_dispositivos=total, total_kg=round(sum(r["peso_kg"] for r in rows), 2),
        tasa_reutilizacion_pct=rate(1), tasa_reciclaje_pct=rate(2),
        total_lotes=cursor.fetchone()["total"], equipos_en_proceso=sum(r["destino"] is None for r in rows),
        distribucion_estados=states, distribucion_categorias=categories,
    )


@router.get("/batches", response_model=List[LoteResponse])
def listar_lotes(
    db=Depends(get_db),
    _current_user: dict = Depends(get_current_user),
):
    cursor = db.cursor()
    cursor.execute("SELECT * FROM lote ORDER BY id_lote DESC")
    return [dict(r) for r in cursor.fetchall()]


@router.post("/batches", response_model=LoteResponse, status_code=status.HTTP_201_CREATED)
def crear_lote(
    lote_in: LoteCreate,
    db=Depends(get_db),
    _current_user: dict = Depends(RoleChecker(["ROL_ADMIN", "ROL_OPERADOR"])),
):
    cursor = db.cursor()
    cursor.execute("SELECT id_lote FROM lote WHERE codigo_lote = ?", (lote_in.codigo_lote,))
    if cursor.fetchone():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un lote con el código '{lote_in.codigo_lote}'.",
        )
    cursor.execute(
        """INSERT INTO lote (codigo_lote, id_generador, cantidad_declarada, peso_declarado_kg, observaciones, generador_nombre, centro_nombre)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (lote_in.codigo_lote, lote_in.id_generador, lote_in.cantidad_declarada, lote_in.peso_declarado_kg, lote_in.observaciones,
         lote_in.generador_nombre, lote_in.centro_nombre),
    )
    cursor.execute("SELECT * FROM lote WHERE codigo_lote = ?", (lote_in.codigo_lote,))
    return dict(cursor.fetchone())


@router.get("/centers", response_model=List[CentroResponse])
def listar_centros(
    db=Depends(get_db),
    _current_user: dict = Depends(get_current_user),
):
    cursor = db.cursor()
    cursor.execute("SELECT * FROM centro_acopio WHERE activo = 1 ORDER BY id_centro ASC")
    return [dict(r) for r in cursor.fetchall()]


@router.post("/evaluations", status_code=status.HTTP_201_CREATED)
def registrar_evaluacion_tecnica(
    eval_in: EvaluacionCreate,
    request: Request,
    db=Depends(get_db),
    current_user: dict = Depends(RoleChecker(["ROL_TECNICO"])),
):
    """Registra la evaluación técnica (RN-02 / RN-04) y publica evento de auditoría."""
    cursor = db.cursor()
    custody.lock_inventory(cursor)
    cursor.execute("SELECT id_dispositivo FROM dispositivo WHERE codigo_qr = ?", (eval_in.codigo_qr,))
    disp = cursor.fetchone()
    if not disp:
        raise HTTPException(status_code=404, detail="Dispositivo no encontrado.")

    if bool(eval_in.pieza) != bool(eval_in.estado_pieza):
        raise HTTPException(422, "Indica la pieza y su condición, o deja ambos campos vacíos.")
    if eval_in.aprobado_reutilizacion and (eval_in.id_clasificacion != 1 or eval_in.encendido != "OK"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="VIOLACIÓN RN-04: Solo un equipo reutilizable que encienda correctamente puede autorizarse para donación.",
        )

    disp_id = disp["id_dispositivo"]
    cursor.execute("""SELECT id_dispositivo,id_clasificacion,diagnostico_funcional,diagnostico_estetico,
                             aprobado_reutilizacion,encendido,pieza,estado_pieza
                      FROM evaluacion_tecnica WHERE id_tecnico=? AND operacion=?""",
                   (current_user["user_id"], eval_in.operacion))
    prior = cursor.fetchone()
    values = (disp_id, eval_in.id_clasificacion, eval_in.diagnostico_funcional, eval_in.diagnostico_estetico,
              int(eval_in.aprobado_reutilizacion), eval_in.encendido, eval_in.pieza, eval_in.estado_pieza)
    if prior:
        if tuple(dict(prior).values()) != values:
            raise HTTPException(409, "Esta operación ya se usó con otros datos. Actualiza el expediente.")
        return {"message": "Evaluación ya guardada", "codigo_qr": eval_in.codigo_qr}
    custody.writable(cursor, disp_id)
    cursor.execute(
        """INSERT INTO evaluacion_tecnica
           (id_dispositivo, id_clasificacion, diagnostico_funcional, diagnostico_estetico, aprobado_reutilizacion,
            encendido,pieza,estado_pieza,id_tecnico,operacion)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (*values, current_user["user_id"], eval_in.operacion),
    )
    new_state = {1: 5 if eval_in.aprobado_reutilizacion else 3, 2: 4, 3: 6, 4: 6}
    custody.record(cursor, disp_id, new_state[eval_in.id_clasificacion], current_user["user_id"],
                   f"Diagnóstico: {eval_in.diagnostico_funcional}")
    db.commit()

    event_publisher.publish(
        "EVALUATION_RECORDED",
        eval_in.codigo_qr,
        {
            "id_clasificacion": eval_in.id_clasificacion,
            "aprobado_reutilizacion": eval_in.aprobado_reutilizacion,
            "usuario": current_user["username"],
        },
        correlation_id=getattr(request.state, "request_id", None),
    )
    return {"message": "Evaluación técnica registrada con éxito", "codigo_qr": eval_in.codigo_qr}


@router.post("/final-destination")
def registrar_destino_final(
    dest_in: DestinoFinalCreate,
    request: Request,
    db=Depends(get_db),
    current_user: dict = Depends(RoleChecker(["ROL_ADMIN", "ROL_LOGISTICA"])),
):
    """Cierre formal de trazabilidad (RN-08) y notificación asíncrona."""
    cursor = db.cursor()
    custody.lock_inventory(cursor)
    cursor.execute("SELECT id_dispositivo, fecha_registro FROM dispositivo WHERE codigo_qr=?", (dest_in.codigo_qr,))
    disp = cursor.fetchone()
    if not disp:
        raise HTTPException(404, "Dispositivo no encontrado.")
    disp_id = disp["id_dispositivo"]
    custody.writable(cursor, disp_id)
    evaluation = _obtener_dispositivo_completo(cursor, disp_id)["evaluacion"]
    if not evaluation:
        raise HTTPException(409, "El cierre requiere evaluación técnica.")
    kind = dest_in.id_tipo_destino
    allowed = {1: {1} if evaluation["aprobado_reutilizacion"] else set(), 2: set(), 3: {2}, 4: {2, 3}}
    if kind not in allowed.get(evaluation["id_clasificacion"], set()):
        raise HTTPException(409, "Destino incompatible con el dictamen técnico.")
    if not _business_date(disp["fecha_registro"]) <= dest_in.fecha_entrega <= _business_date():
        raise HTTPException(422, "La fecha debe estar entre el registro y hoy.")
    if kind == 1 and evaluation["encendido"] != "OK":
        raise HTTPException(409, "Se requiere un nuevo dictamen con encendido comprobado.")
    service = settings.EVIDENCES_SERVICE_URL.rstrip("/")
    if service:
        try:
            check = httpx.get(f"{service}/api/v1/evidences/check-photo/{disp_id}",
                              headers=build_forward_headers(request), timeout=8)
            check.raise_for_status()
            available = check.json().get("available") is True
        except (httpx.HTTPError, ValueError):
            raise HTTPException(503, "No se pudo verificar la fotografía. Vuelve a intentarlo.") from None
    elif settings.STORAGE_MODE.lower() == "local":
        from microservices.shared.photos import available as check_local
        available = check_local(cursor, disp_id, settings)
    else:
        raise HTTPException(503, "El servicio de evidencias no está configurado.")
    if not available:
        raise HTTPException(409, "Adjunta una fotografía legible del equipo antes de cerrar.")
    cursor.execute("""INSERT INTO destino_final
        (id_dispositivo,id_tipo_destino,entidad_receptora,certificado_numero,fecha_entrega,observaciones)
        VALUES (?,?,?,?,?,?)""", (disp_id, kind, dest_in.entidad_receptora, dest_in.certificado_numero,
                                   dest_in.fecha_entrega.isoformat(), dest_in.observaciones))
    custody.record(cursor, disp_id, 7, current_user["user_id"],
                   f"Entrega {dest_in.fecha_entrega} a {dest_in.entidad_receptora}. Acta {dest_in.certificado_numero}")
    db.commit()

    event_publisher.publish(
        "FINAL_DESTINATION_RECORDED",
        dest_in.codigo_qr,
        {
            "entidad_receptora": dest_in.entidad_receptora,
            "certificado_numero": dest_in.certificado_numero,
            "fecha_entrega": dest_in.fecha_entrega.isoformat(), "id_tipo_destino": kind,
            "usuario": current_user["username"],
        },
        correlation_id=getattr(request.state, "request_id", None),
    )
    return {"message": "Trazabilidad cerrada exitosamente", "codigo_qr": dest_in.codigo_qr}


@router.post("", response_model=DispositivoResponse, status_code=status.HTTP_201_CREATED)
def registrar_dispositivo(
    device_in: DispositivoCreate,
    request: Request,
    response: Response,
    db=Depends(get_db),
    current_user: dict = Depends(RoleChecker(["ROL_ADMIN", "ROL_OPERADOR"])),
):
    cursor = db.cursor()
    custody.lock_inventory(cursor)
    cursor.execute("SELECT id_dispositivo FROM dispositivo WHERE codigo_qr = ?", (device_in.codigo_qr,))
    if cursor.fetchone():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"ERROR CP-02: Ya existe un dispositivo registrado con el código QR '{device_in.codigo_qr}'.",
        )

    if device_in.id_lote is not None:
        cursor.execute("SELECT centro_nombre FROM lote WHERE id_lote=?", (device_in.id_lote,))
        lot = cursor.fetchone()
        if not lot:
            raise HTTPException(422, "El lote no existe.")
        cursor.execute("SELECT nombre FROM centro_acopio WHERE id_centro=?", (device_in.id_centro_inicial,))
        center = cursor.fetchone()
        if lot["centro_nombre"] and (not center or center["nombre"] != lot["centro_nombre"]):
            raise HTTPException(409, "Elige el centro de recepción correspondiente al lote.")
    custody.check_capacity(cursor, device_in.id_centro_inicial, 1, device_in.peso_kg)
    cursor.execute(
        """INSERT INTO dispositivo
           (codigo_qr, numero_serie, id_modelo, id_lote, id_condicion, peso_kg, observaciones, id_centro_actual, categoria, modelo, specs, activo)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
        (
            device_in.codigo_qr,
            device_in.numero_serie,
            device_in.id_modelo,
            device_in.id_lote,
            device_in.id_condicion,
            device_in.peso_kg,
            device_in.observaciones,
            device_in.id_centro_inicial, device_in.categoria, device_in.modelo, device_in.specs,
        ),
    )
    cursor.execute("SELECT id_dispositivo FROM dispositivo WHERE codigo_qr = ?", (device_in.codigo_qr,))
    row_new = cursor.fetchone()
    new_id = row_new["id_dispositivo"] if isinstance(row_new, dict) else row_new[0]

    cursor.execute(
        """INSERT INTO historial_estado (id_dispositivo, numero_secuencia, id_estado, id_usuario, observacion)
           VALUES (?, 1, 1, ?, 'Ingreso inicial registrado en recepción')""",
        (new_id, current_user["user_id"]),
    )
    db.commit()
    response.headers["Location"] = f"/api/v1/devices/{new_id}"
    created = _obtener_dispositivo_completo(cursor, new_id)

    event_publisher.publish(
        "DEVICE_REGISTERED",
        device_in.codigo_qr,
        {"id_dispositivo": new_id, "peso_kg": device_in.peso_kg, "usuario": current_user["username"]},
        correlation_id=getattr(request.state, "request_id", None),
    )
    return created


@router.get("", response_model=Union[DispositivoPage, List[DispositivoResponse]])
def listar_dispositivos(
    search: Optional[str] = Query(None),
    id_condicion: Optional[int] = Query(None),
    id_estado: Optional[int] = Query(None),
    id_centro: Optional[int] = Query(None),
    id_lote: Optional[int] = Query(None),
    solo_activos: bool = Query(True),
    sort: str = Query("id_dispositivo"),
    order: Literal["asc", "desc"] = Query("desc"),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    paginated: bool = Query(False),
    db=Depends(get_db),
    _current_user: dict = Depends(get_current_user),
):
    cursor = db.cursor()
    where_clauses = ["1=1"]
    params = []

    if solo_activos:
        where_clauses.append("(d.activo IS NULL OR d.activo = 1)")
    if search:
        where_clauses.append("(d.codigo_qr LIKE ? OR d.numero_serie LIKE ?)")
        params.extend([f"%{search}%", f"%{search}%"])
    if id_condicion:
        where_clauses.append("d.id_condicion = ?")
        params.append(id_condicion)
    if id_centro:
        where_clauses.append("d.id_centro_actual = ?")
        params.append(id_centro)
    if id_lote:
        where_clauses.append("d.id_lote = ?")
        params.append(id_lote)
    if id_estado:
        where_clauses.append(
            """d.id_dispositivo IN (
                SELECT h.id_dispositivo FROM historial_estado h
                WHERE h.id_estado = ? AND h.fecha_fin IS NULL
            )"""
        )
        params.append(id_estado)

    where_sql = " AND ".join(where_clauses)
    cursor.execute(f"SELECT COUNT(*) as total FROM dispositivo d WHERE {where_sql}", tuple(params))
    count_row = cursor.fetchone()
    total = count_row["total"] if isinstance(count_row, dict) else count_row[0]

    allowed_sorts = {
        "id_dispositivo": "d.id_dispositivo",
        "fecha_registro": "d.fecha_registro",
        "peso_kg": "d.peso_kg",
        "codigo_qr": "d.codigo_qr",
    }
    sort_col = allowed_sorts.get(sort, "d.id_dispositivo")
    sort_dir = "ASC" if order.lower() == "asc" else "DESC"

    cursor.execute(
        f"""SELECT d.id_dispositivo FROM dispositivo d
            WHERE {where_sql}
            ORDER BY {sort_col} {sort_dir}, d.id_dispositivo {sort_dir}
            LIMIT ? OFFSET ?""",
        tuple(list(params) + [limit, offset]),
    )
    ids = [r["id_dispositivo"] if isinstance(r, dict) else r[0] for r in cursor.fetchall()]
    items = [_obtener_dispositivo_completo(cursor, i) for i in ids]

    if paginated:
        return DispositivoPage(items=items, total=total, limit=limit, offset=offset)
    return items


@router.get("/id/{id}", response_model=DispositivoResponse)
def obtener_dispositivo_por_id(
    id: int = ApiPath(..., gt=0),
    db=Depends(get_db),
    _current_user: dict = Depends(get_current_user),
):
    cursor = db.cursor()
    disp = _obtener_dispositivo_completo(cursor, id)
    if not disp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Dispositivo con ID '{id}' no encontrado.")
    return disp


@router.get("/{identifier}/full-dossier", response_model=FullDossierResponse)
async def obtener_dossier_completo(
    request: Request,
    identifier: str = ApiPath(..., description="Código QR o ID numérico del dispositivo"),
    db=Depends(get_db),
    _current_user: dict = Depends(get_current_user),
):
    """
    Orquesta comunicación síncrona entre microservicios:
    1) Lee ficha + historial desde devices-service (BD relacional).
    2) Consulta evidencias S3 en evidences-service.
    3) Consulta capacidad logística en network-service.
    """
    cursor = db.cursor()
    disp_id = _resolver_id_dispositivo(cursor, identifier)
    if not disp_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró ningún dispositivo con el identificador '{identifier}'.",
        )
    disp = _obtener_dispositivo_completo(cursor, disp_id)
    codigo_qr = disp["codigo_qr"]

    fwd_headers = build_forward_headers(request)
    evidences_list: List[Dict] = []
    network_summary: Optional[Dict] = None
    service_status = {"devices-service": "ok", "evidences-service": "unconfigured", "network-service": "unconfigured"}

    evidences_url = os.getenv("EVIDENCES_SERVICE_URL", settings.EVIDENCES_SERVICE_URL).rstrip("/")
    network_url = os.getenv("NETWORK_SERVICE_URL", settings.NETWORK_SERVICE_URL).rstrip("/")

    async with httpx.AsyncClient(timeout=4.0) as client:
        if evidences_url:
            try:
                ev_res = await client.get(
                    f"{evidences_url}/api/v1/evidences/list/{quote(codigo_qr, safe='')}",
                    headers=fwd_headers,
                )
                if ev_res.status_code == 200:
                    evidences_list = ev_res.json().get("evidencias", [])
                    service_status["evidences-service"] = "ok"
                else:
                    service_status["evidences-service"] = f"http_{ev_res.status_code}"
            except httpx.HTTPError:
                service_status["evidences-service"] = "unreachable"

        if network_url:
            try:
                net_res = await client.get(
                    f"{network_url}/api/v1/network/capacity-summary",
                    headers=fwd_headers,
                )
                if net_res.status_code == 200:
                    network_summary = net_res.json()
                    service_status["network-service"] = "ok"
                else:
                    service_status["network-service"] = f"http_{net_res.status_code}"
            except httpx.HTTPError:
                service_status["network-service"] = "unreachable"

    return FullDossierResponse(
        dispositivo=disp,
        evidencias=evidences_list,
        total_evidencias=len(evidences_list),
        red_logistica=network_summary,
        service_status=service_status,
    )


@router.get("/{identifier}/traceability", response_model=HistorialTrazabilidadResponse)
@router.get("/{identifier}/trazabilidad", response_model=HistorialTrazabilidadResponse, include_in_schema=False)
def consultar_historial_trazabilidad(
    identifier: str = ApiPath(...),
    db=Depends(get_db),
    _current_user: dict = Depends(get_current_user),
):
    cursor = db.cursor()
    disp_id = _resolver_id_dispositivo(cursor, identifier)
    if not disp_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró ningún dispositivo con el identificador '{identifier}'.",
        )
    disp = _obtener_dispositivo_completo(cursor, disp_id)
    return HistorialTrazabilidadResponse(
        id_dispositivo=disp["id_dispositivo"],
        codigo_qr=disp["codigo_qr"],
        total_eventos=len(disp.get("historial", [])),
        historial=disp.get("historial", []),
    )


@router.get("/{identifier}", response_model=DispositivoResponse)
def consultar_trazabilidad_dispositivo(
    identifier: str = ApiPath(...),
    db=Depends(get_db),
    _current_user: dict = Depends(get_current_user),
):
    cursor = db.cursor()
    disp_id = _resolver_id_dispositivo(cursor, identifier)
    if not disp_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró ningún dispositivo con el identificador '{identifier}'.",
        )
    return _obtener_dispositivo_completo(cursor, disp_id)


@router.patch("/{identifier}", response_model=DispositivoResponse)
def actualizar_dispositivo_parcial(
    identifier: str = ApiPath(...),
    update_in: DispositivoUpdate = ...,
    db=Depends(get_db),
    _current_user: dict = Depends(RoleChecker(["ROL_ADMIN", "ROL_OPERADOR", "ROL_TECNICO"])),
):
    cursor = db.cursor()
    custody.lock_inventory(cursor)
    disp_id = _resolver_id_dispositivo(cursor, identifier)
    if not disp_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dispositivo no encontrado.")

    custody.writable(cursor, disp_id)
    cambios = update_in.model_dump(exclude_unset=True)
    cursor.execute("SELECT revision FROM dispositivo WHERE id_dispositivo=?", (disp_id,))
    if cursor.fetchone()["revision"] != cambios.pop("revision"):
        raise HTTPException(409, "Otra persona modificó el equipo. Actualiza el inventario antes de editar.")
    if not cambios:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No se enviaron campos válidos para actualizar.",
        )

    fields = []
    params = []
    if "numero_serie" in cambios:
        fields.append("numero_serie = ?")
        params.append(cambios["numero_serie"])
    if "id_modelo" in cambios:
        fields.append("id_modelo = ?")
        params.append(cambios["id_modelo"])
    if "id_condicion" in cambios:
        fields.append("id_condicion = ?")
        params.append(cambios["id_condicion"])
    if "peso_kg" in cambios:
        if cambios["peso_kg"] is not None and cambios["peso_kg"] <= 0:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="El peso debe ser mayor a 0 kg.")
        fields.append("peso_kg = ?")
        params.append(cambios["peso_kg"])
    if "observaciones" in cambios:
        fields.append("observaciones = ?")
        params.append(cambios["observaciones"])
    if "id_centro" in cambios:
        raise HTTPException(409, "Usa el módulo de traslados para cambiar el centro.")
    if "specs" in cambios:
        fields.append("specs = ?")
        params.append(cambios["specs"])
    if "peso_kg" in cambios:
        current = _obtener_dispositivo_completo(cursor, disp_id)
        if cambios["peso_kg"] is None:
            raise HTTPException(422, "El peso es obligatorio.")
        custody.check_capacity(cursor, current["id_centro_actual"], 0, cambios["peso_kg"] - current["peso_kg"])

    if fields:
        params.append(disp_id)
        cursor.execute(f"UPDATE dispositivo SET revision=revision+1, {', '.join(fields)} WHERE id_dispositivo = ?", tuple(params))

    return _obtener_dispositivo_completo(cursor, disp_id)


@router.put("/{identifier}", response_model=DispositivoResponse)
def actualizar_dispositivo(
    identifier: str = ApiPath(...),
    update_in: DispositivoUpdate = ...,
    db=Depends(get_db),
    current_user: dict = Depends(RoleChecker(["ROL_ADMIN", "ROL_OPERADOR", "ROL_TECNICO"])),
):
    return actualizar_dispositivo_parcial(identifier, update_in, db, current_user)


@router.delete("/{identifier}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_dispositivo(
    request: Request,
    baja_in: Optional[BajaDispositivoRequest] = Body(default=None),
    identifier: str = ApiPath(...),
    db=Depends(get_db),
    current_user: dict = Depends(RoleChecker(["ROL_ADMIN"])),
):
    motivo = (baja_in or BajaDispositivoRequest()).motivo
    cursor = db.cursor()
    custody.lock_inventory(cursor)
    disp_id = _resolver_id_dispositivo(cursor, identifier)
    if not disp_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dispositivo no encontrado.")

    custody.writable(cursor, disp_id)
    disp = _obtener_dispositivo_completo(cursor, disp_id)
    cursor.execute("UPDATE dispositivo SET activo = 0 WHERE id_dispositivo = ?", (disp_id,))
    cursor.execute(
        "UPDATE historial_estado SET fecha_fin = datetime('now') WHERE id_dispositivo = ? AND fecha_fin IS NULL",
        (disp_id,),
    )
    cursor.execute("SELECT COUNT(*) as cant FROM historial_estado WHERE id_dispositivo = ?", (disp_id,))
    seq = (cursor.fetchone()["cant"] or 0) + 1
    cursor.execute(
        """INSERT INTO historial_estado (id_dispositivo, numero_secuencia, id_estado, id_usuario, observacion)
           VALUES (?, ?, 8, ?, ?)""",
        (disp_id, seq, current_user["user_id"], motivo),
    )
    db.commit()

    event_publisher.publish(
        "DEVICE_DEACTIVATED",
        disp["codigo_qr"],
        {"id_dispositivo": disp_id, "usuario": current_user["username"]},
        correlation_id=getattr(request.state, "request_id", None),
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{identifier}/transition-state", response_model=DispositivoResponse)
def cambiar_estado_dispositivo(
    request: Request,
    identifier: str = ApiPath(...),
    transicion: CambioEstadoRequest = ...,
    db=Depends(get_db),
    current_user: dict = Depends(RoleChecker(["ROL_ADMIN", "ROL_TECNICO", "ROL_LOGISTICA"])),
):
    cursor = db.cursor()
    custody.lock_inventory(cursor)
    disp_id = _resolver_id_dispositivo(cursor, identifier)
    if not disp_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Dispositivo '{identifier}' no encontrado.")

    custody.writable(cursor, disp_id)
    if transicion.id_estado_nuevo != 2 or custody.latest(cursor, disp_id) != 1:
        raise HTTPException(409, "Solo se permite recepción inicial. Usa evaluación, destino o baja para los demás estados.")
    custody.record(cursor, disp_id, 2, current_user["user_id"], transicion.observacion)
    db.commit()
    updated = _obtener_dispositivo_completo(cursor, disp_id)

    event_publisher.publish(
        "STATE_CHANGED",
        updated["codigo_qr"],
        {
            "id_estado_nuevo": transicion.id_estado_nuevo,
            "observacion": transicion.observacion,
            "usuario": current_user["username"],
        },
        correlation_id=getattr(request.state, "request_id", None),
    )
    return updated




@app.get("/health", response_model=HealthResponse, tags=["Sistema"])
@app.get("/api/v1/devices/health", response_model=HealthResponse, include_in_schema=False)
def health_check():
    db_ok = check_db_health()
    return HealthResponse(
        status="healthy" if db_ok else "degraded",
        service="devices-service",
        environment=settings.ENVIRONMENT,
        database="connected" if db_ok else "unavailable",
    )


app.include_router(router)
