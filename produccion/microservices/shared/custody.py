"""Operaciones transaccionales compartidas por el inventario y la logística."""
from datetime import date, timedelta
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from .database import get_db, is_postgres
from .schemas import MovimientoCreate
from .security import RoleChecker, get_current_user

router = APIRouter()
logistics = RoleChecker(["ROL_ADMIN", "ROL_LOGISTICA"])
STATES = ("SIN_HISTORIAL", "REGISTRADO", "RECOLECTADO", "EVALUADO", "EN_REACONDICIONAMIENTO",
          "LISTO_DONACION", "TRANSFERIDO_RECICLAJE", "TRAZABILIDAD_CERRADA", "BAJA_TECNICA")


def lock_inventory(cur):
    # Serialize capacity reservations and state changes across replicas.
    cur.execute("SELECT pg_advisory_xact_lock(740914)" if is_postgres() else "BEGIN IMMEDIATE")


def pending(cur, device):
    cur.execute("""SELECT 1 FROM detalle_movimiento d JOIN movimiento m ON m.id_movimiento=d.id_movimiento
                   WHERE d.id_dispositivo=? AND m.fecha_entrega IS NULL""", (device,))
    return cur.fetchone() is not None


def latest(cur, device):
    cur.execute("""SELECT id_estado FROM historial_estado WHERE id_dispositivo=?
                   ORDER BY numero_secuencia DESC, id_historial DESC LIMIT 1""", (device,))
    row = cur.fetchone()
    return row["id_estado"] if row else 1


def writable(cur, device):
    cur.execute("SELECT activo FROM dispositivo WHERE id_dispositivo=?", (device,))
    row = cur.fetchone()
    if not row:
        raise HTTPException(404, "Equipo inexistente.")
    if not row["activo"] or latest(cur, device) in (7, 8) or pending(cur, device):
        raise HTTPException(409, "El equipo está cerrado, retirado o en tránsito.")


def record(cur, device, state, user, note):
    cur.execute("""UPDATE historial_estado SET fecha_fin=CURRENT_TIMESTAMP
                   WHERE id_dispositivo=? AND fecha_fin IS NULL""", (device,))
    cur.execute("""INSERT INTO historial_estado(id_dispositivo, numero_secuencia, id_estado, id_usuario, observacion)
                   SELECT ?, COALESCE(MAX(numero_secuencia),0)+1, ?, ?, ?
                   FROM historial_estado WHERE id_dispositivo=?""", (device, state, user, note, device))


def check_capacity(cur, center, units, kg):
    cur.execute("""SELECT capacidad_max_unidades, capacidad_max_kg FROM centro_acopio
                   WHERE id_centro=? AND activo=1""", (center,))
    limits = cur.fetchone()
    if not limits:
        raise HTTPException(409, "Centro de acopio inactivo o inexistente.")
    cur.execute("""SELECT COUNT(*) AS unidades, COALESCE(SUM(peso_kg),0) AS peso FROM dispositivo d
                   WHERE id_centro_actual=? AND activo=1
                   AND NOT EXISTS (SELECT 1 FROM destino_final f WHERE f.id_dispositivo=d.id_dispositivo)""", (center,))
    inventory = cur.fetchone()
    cur.execute("""SELECT COUNT(*) AS unidades, COALESCE(SUM(d.peso_kg),0) AS peso
                   FROM detalle_movimiento d JOIN movimiento m ON m.id_movimiento=d.id_movimiento
                   WHERE m.destino=? AND m.fecha_entrega IS NULL""", (center,))
    reserved = cur.fetchone()
    if (inventory["unidades"] + reserved["unidades"] + units > limits["capacidad_max_unidades"]
            or inventory["peso"] + reserved["peso"] + kg > limits["capacidad_max_kg"] + 1e-9):
        raise HTTPException(409, "Capacidad insuficiente en el centro de destino.")


@router.get("/movements")
def list_movements(db=Depends(get_db), user=Depends(get_current_user)):
    cur = db.cursor()
    cur.execute("""SELECT m.*, o.nombre AS nombre_origen, t.nombre AS nombre_destino,
                   d.id_dispositivo, d.id_evidencia, d.peso_kg, e.codigo_qr
                   FROM movimiento m JOIN detalle_movimiento d ON m.id_movimiento=d.id_movimiento
                   JOIN dispositivo e ON d.id_dispositivo=e.id_dispositivo
                   JOIN centro_acopio o ON m.origen=o.id_centro JOIN centro_acopio t ON m.destino=t.id_centro
                   ORDER BY m.id_movimiento DESC,d.numero_linea""")
    movements = {}
    for row in cur.fetchall():
        item = dict(row)
        detail = {key: item.pop(key) for key in ("id_dispositivo", "codigo_qr", "id_evidencia", "peso_kg")}
        item["detalle"] = []
        movements.setdefault(item["id_movimiento"], item)["detalle"].append(detail)
    return list(movements.values())


@router.post("/movements", status_code=201)
def dispatch(data: MovimientoCreate, db=Depends(get_db), user=Depends(logistics)):
    if data.origen == data.destino or len(set(data.codigos)) != len(data.codigos):
        raise HTTPException(422, "Usa centros distintos y equipos sin repetir.")
    cur = db.cursor()
    lock_inventory(cur)
    cur.execute("""SELECT a.capacidad_max_kg FROM arista_red a
                   JOIN centro_acopio o ON COALESCE(o.nodo_logistico,o.codigo_centro)=a.codigo_origen
                   JOIN centro_acopio t ON COALESCE(t.nodo_logistico,t.codigo_centro)=a.codigo_destino
                   WHERE o.id_centro=? AND t.id_centro=? AND o.activo=1 AND t.activo=1 AND a.activa=1""",
                (data.origen, data.destino))
    route = cur.fetchone()
    if not route:
        raise HTTPException(409, "No hay una ruta activa entre esos centros.")
    items = []
    for qr in data.codigos:
        cur.execute("""SELECT id_dispositivo,peso_kg FROM dispositivo
                       WHERE codigo_qr=? AND id_centro_actual=?""", (qr, data.origen))
        row = cur.fetchone()
        if not row:
            raise HTTPException(409, "El equipo no está en el origen indicado.")
        device = row["id_dispositivo"]
        writable(cur, device)
        cur.execute("SELECT MAX(id_evidencia) AS foto FROM evidencia WHERE id_dispositivo=?", (device,))
        photo = cur.fetchone()["foto"]
        if not photo:
            raise HTTPException(409, "Cada equipo necesita una evidencia antes del envío.")
        items.append((device, row["peso_kg"], photo))
    kg = sum(item[1] for item in items)
    check_capacity(cur, data.destino, len(items), kg)
    today = date.today()
    week = (today - timedelta(days=today.weekday())).isoformat()
    cur.execute("""SELECT COALESCE(SUM(d.peso_kg),0) AS total FROM movimiento m
                   JOIN detalle_movimiento d ON d.id_movimiento=m.id_movimiento
                   WHERE m.origen=? AND m.destino=? AND m.semana=?""", (data.origen, data.destino, week))
    if cur.fetchone()["total"] + kg > float(route["capacidad_max_kg"]) + 1e-9:
        raise HTTPException(409, "El envío supera la capacidad semanal de la ruta.")
    code = "MOV-" + uuid4().hex
    cur.execute("""INSERT INTO movimiento(codigo,origen,destino,transportista,responsable,semana,observaciones)
                   VALUES (?,?,?,?,?,?,?)""",
                (code, data.origen, data.destino, data.transportista, user["user_id"], week, data.observaciones))
    cur.execute("SELECT id_movimiento FROM movimiento WHERE codigo=?", (code,))
    mid = cur.fetchone()["id_movimiento"]
    for line, (device, weight, photo) in enumerate(items, 1):
        cur.execute("""INSERT INTO detalle_movimiento(id_movimiento,numero_linea,id_dispositivo,peso_kg,id_evidencia)
                       VALUES (?,?,?,?,?)""", (mid, line, device, weight, photo))
        record(cur, device, latest(cur, device), user["user_id"], f"Despacho {code}")
    db.commit()
    return {"codigo": code, "id_movimiento": mid}


@router.post("/movements/{mid}/deliver")
def deliver(mid: int, db=Depends(get_db), user=Depends(logistics)):
    cur = db.cursor()
    lock_inventory(cur)
    cur.execute("SELECT * FROM movimiento WHERE id_movimiento=?", (mid,))
    movement = cur.fetchone()
    if not movement:
        raise HTTPException(404, "Traslado inexistente.")
    if movement["fecha_entrega"]:
        raise HTTPException(409, "El traslado ya fue recibido.")
    check_capacity(cur, movement["destino"], 0, 0)
    cur.execute("""SELECT d.id_dispositivo, e.id_centro_actual, e.activo FROM detalle_movimiento d
                   JOIN dispositivo e ON e.id_dispositivo=d.id_dispositivo WHERE d.id_movimiento=?
                   ORDER BY d.numero_linea""", (mid,))
    rows = cur.fetchall()
    if not rows:
        raise HTTPException(409, "Manifiesto vacío.")
    for row in rows:
        if row["id_centro_actual"] != movement["origen"] or not row["activo"]:
            raise HTTPException(409, "El inventario cambió durante el traslado.")
        device = row["id_dispositivo"]
        state = latest(cur, device)
        cur.execute("UPDATE dispositivo SET id_centro_actual=? WHERE id_dispositivo=?", (movement["destino"], device))
        record(cur, device, 2 if state == 1 else state, user["user_id"], f"Entrega {movement['codigo']}")
    cur.execute("UPDATE movimiento SET fecha_entrega=CURRENT_TIMESTAMP, receptor=? WHERE id_movimiento=?",
                (user["user_id"], mid))
    db.commit()
    return {"codigo": movement["codigo"], "estado": "ENTREGADO"}
