import importlib.util
import base64
import io
import json
import runpy
import sqlite3
import sys
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parents[2] / "produccion"
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")
TEST_PASSWORD = "Test-Integration-Password-2026!"


def _load_service_app(service_dir: str, module_alias: str):
    main_path = ROOT_DIR / "microservices" / service_dir / "app" / "main.py"
    spec = importlib.util.spec_from_file_location(module_alias, main_path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[module_alias] = module
    spec.loader.exec_module(module)
    return module.app


@pytest.fixture()
def micro_clients(tmp_path, monkeypatch):
    db_file = tmp_path / "ecoraee_micro_test.db"
    storage_dir = tmp_path / "local_evidences"
    monkeypatch.setenv("ENVIRONMENT", "test")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file.as_posix()}")
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-for-microservices-at-least-32-chars")
    monkeypatch.setenv("STORAGE_MODE", "local")
    monkeypatch.setenv("LOCAL_STORAGE_DIR", str(storage_dir))
    monkeypatch.setenv("S3_BUCKET_NAME", "test-ecoraee-bucket")
    monkeypatch.setenv("SQS_QUEUE_URL", "")
    monkeypatch.setenv("EVIDENCES_SERVICE_URL", "")
    monkeypatch.setenv("NETWORK_SERVICE_URL", "")
    monkeypatch.setenv("DEVICES_SERVICE_URL", "")

    from microservices.shared.database import get_connection, init_db
    from microservices.shared.security import get_password_hash

    init_db()
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO usuario (id_usuario, username, password_hash, role, activo) VALUES (?, ?, ?, ?, 1)",
            (1, "admin_sys", get_password_hash(TEST_PASSWORD), "ROL_ADMIN"),
        )
        cursor.execute(
            "INSERT INTO usuario (id_usuario, username, password_hash, role, activo) VALUES (?, ?, ?, ?, 1)",
            (2, "operador_carlos", get_password_hash(TEST_PASSWORD), "ROL_OPERADOR"),
        )
        conn.commit()
    finally:
        conn.close()

    auth_app = _load_service_app("auth-service", "ecoraee_auth_svc_main")
    devices_app = _load_service_app("devices-service", "ecoraee_devices_svc_main")
    evidences_app = _load_service_app("evidences-service", "ecoraee_evidences_svc_main")
    network_app = _load_service_app("network-service", "ecoraee_network_svc_main")

    with (
        TestClient(auth_app) as auth_c,
        TestClient(devices_app) as devices_c,
        TestClient(evidences_app) as evidences_c,
        TestClient(network_app) as network_c,
    ):
        yield {
            "auth": auth_c,
            "devices": devices_c,
            "evidences": evidences_c,
            "network": network_c,
            "db_file": db_file,
            "storage": storage_dir,
        }


def _login(auth_client: TestClient, username: str = "admin_sys") -> str:
    res = auth_client.post("/api/v1/auth/login", data={"username": username, "password": TEST_PASSWORD})
    assert res.status_code == 200, res.text
    return res.json()["access_token"]


def test_network_reads_changed_capacities_and_never_fabricates_data(micro_clients):
    from microservices.shared.database import init_db

    client = micro_clients["network"]
    headers = {"Authorization": "Bearer " + _login(micro_clients["auth"])}
    url = "/api/v1/network/optimize-flow"
    result = client.get(url, headers=headers).json()
    assert "ejemplo" in result["origen_datos"]
    assert result["corte_minimo_capacidad_kg"] == result["flujo_maximo_total_kg"] == 3100
    assert len(result["detalle_aristas"]) == 9
    db = sqlite3.connect(micro_clients["db_file"])
    try:
        db.execute("""UPDATE arista_red SET capacidad_max_kg=900
                      WHERE codigo_origen='CAMPUS_MATRIZ' AND codigo_destino='GESTOR_RECICLAJE'""")
        db.commit()
        init_db()
        summary = client.get("/api/v1/network/capacity-summary", headers=headers).json()
        assert summary["flujo_maximo_base_kg"] == 2500
        assert summary["flujo_maximo_contingencia_kg"] == 2000
        assert summary["impacto_contingencia_pct"] == 20
        db.execute("""UPDATE arista_red SET capacidad_max_kg=100
                      WHERE codigo_origen='CAMPUS_MATRIZ' AND codigo_destino='GESTOR_RECICLAJE'""")
        db.commit()
        low = client.get(url + "?escenario=CONTINGENCIA", headers=headers).json()
        assert low["flujo_maximo_total_kg"] == low["corte_minimo_capacidad_kg"] == 1700
        db.execute("UPDATE arista_red SET activa = 0")
        db.commit()
        assert client.get(url, headers=headers).status_code == 503
    finally:
        db.close()


@pytest.mark.parametrize("mode", ["solo_aristas", "aristas_y_nodos"])
def test_quito_flow_and_cut(mode):
    path = ROOT_DIR.parent / "archivo_academico/math/datasets/red_logistica_quito_corregida.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    algorithm = ROOT_DIR / "microservices/network-service/app/edmonds_karp.py"
    net = runpy.run_path(str(algorithm))["EdmondsKarpFlowNetwork"]()
    outputs = {}
    for node in data["nodos"]:
        name = node["id"]
        outputs[name] = name
        if mode == "aristas_y_nodos" and "capacidad_max" in node:
            outputs[name] = name + "_SALIDA"
            net.add_edge(name, outputs[name], node["capacidad_max"])
    for edge in data["aristas"]:
        net.add_edge(outputs[edge["origen"]], edge["destino"], edge["capacidad"])
    source = data["origen_super_fuente"]
    flow, _ = net.compute_max_flow(source, data["sumidero_super_destino"])
    _, _, cut = net.compute_min_cut(source)
    expected = data["resultados_esperados"][mode]
    assert flow == sum(cap for _, _, cap in cut) == expected["flujo_maximo"]
    assert sorted([u, v] for u, v, _ in cut) == sorted(expected["corte_minimo"])


def test_all_microservices_health_and_observability_headers(micro_clients):
    expected = {
        "auth": "auth-service",
        "devices": "devices-service",
        "evidences": "evidences-service",
        "network": "network-service",
    }
    for key, svc_name in expected.items():
        res = micro_clients[key].get("/health", headers={"X-Request-ID": "req-health-001"})
        assert res.status_code == 200
        body = res.json()
        assert body["status"] == "healthy"
        assert body["service"] == svc_name
        assert body["database"] == "connected"
        assert res.headers.get("X-Request-ID") == "req-health-001"
        assert res.headers.get("X-Service-Name") == svc_name


def test_auth_verify_and_rbac_across_services(micro_clients):
    admin_token = _login(micro_clients["auth"], "admin_sys")
    op_token = _login(micro_clients["auth"], "operador_carlos")

    verify = micro_clients["auth"].post("/api/v1/auth/verify", headers={"Authorization": f"Bearer {admin_token}"})
    assert verify.status_code == 200
    assert verify.json()["valid"] is True
    assert verify.json()["role"] == "ROL_ADMIN"

    # Operador no puede listar usuarios ni registrar evaluaciones técnicas
    assert (
        micro_clients["auth"].get("/api/v1/auth/users", headers={"Authorization": f"Bearer {op_token}"}).status_code
        == 403
    )
    assert (
        micro_clients["devices"]
        .post(
            "/api/v1/devices/evaluations",
            json={
                "codigo_qr": "QR-UIDA-PC-001",
                "id_clasificacion": 1,
                "diagnostico_funcional": "ok",
                "diagnostico_estetico": "ok",
                "aprobado_reutilizacion": True,
            },
            headers={"Authorization": f"Bearer {op_token}"},
        )
        .status_code
        == 403
    )


def test_devices_crud_events_and_network_optimization(micro_clients, monkeypatch):
    sent_sqs = []

    class FakeSQS:
        def send_message(self, **kwargs):
            sent_sqs.append(kwargs)
            return {"MessageId": "msg-test-1"}

    monkeypatch.setenv("SQS_QUEUE_URL", "https://sqs.us-east-1.amazonaws.com/123456789012/test-queue")
    monkeypatch.setattr("microservices.shared.events.boto3.client", lambda svc, region_name=None: FakeSQS())

    token = _login(micro_clients["auth"], "admin_sys")
    headers = {"Authorization": f"Bearer {token}", "X-Request-ID": "trace-crud-001"}

    create_payload = {
        "codigo_qr": "QR-MICRO-001",
        "numero_serie": "SN-MICRO-99",
        "id_modelo": 1,
        "id_lote": 1,
        "id_condicion": 1,
        "peso_kg": 4.2,
        "observaciones": "Registro en microservicio devices-service",
        "id_centro_inicial": 1,
    }
    created = micro_clients["devices"].post("/api/v1/devices", json=create_payload, headers=headers)
    assert created.status_code == 201
    assert created.headers["Location"].startswith("/api/v1/devices/")

    # Cambio de estado y verificación de evento publicado hacia SQS
    moved = micro_clients["devices"].post(
        "/api/v1/devices/QR-MICRO-001/transition-state",
        json={"id_estado_nuevo": 2, "observacion": "Recibido"},
        headers=headers,
    )
    assert moved.status_code == 200
    assert len(moved.json()["historial"]) == 2
    assert len(sent_sqs) == 2
    assert json.loads(sent_sqs[0]["MessageBody"])["event_type"] == "DEVICE_REGISTERED"
    assert json.loads(sent_sqs[1]["MessageBody"])["event_type"] == "STATE_CHANGED"

    # Network service Edmonds-Karp
    net_base = micro_clients["network"].get("/api/v1/network/optimize-flow?escenario=BASE", headers=headers)
    assert net_base.status_code == 200
    assert net_base.json()["flujo_maximo_total_kg"] == pytest.approx(3100.0)

    net_cont = micro_clients["network"].get("/api/v1/network/optimize-flow?escenario=CONTINGENCIA", headers=headers)
    assert net_cont.status_code == 200
    assert net_cont.json()["flujo_maximo_total_kg"] == pytest.approx(2000.0)


def test_inter_service_communication_full_dossier_and_evidences(micro_clients, monkeypatch):
    token = _login(micro_clients["auth"], "admin_sys")
    headers = {"Authorization": f"Bearer {token}", "X-Request-ID": "trace-inter-001"}

    # Subida inválida rechazada antes de guardar
    bad = micro_clients["evidences"].post(
        "/api/v1/evidences/upload/QR-UIDA-PC-001",
        files={"file": ("script.txt", io.BytesIO(b"bad"), "text/plain")},
        headers=headers,
    )
    assert bad.status_code == 415

    # Subida válida en storage local dev
    good = micro_clients["evidences"].post(
        "/api/v1/evidences/upload/QR-UIDA-PC-001",
        files={"file": ("foto.png", io.BytesIO(PNG), "image/png")},
        headers=headers,
    )
    assert good.status_code == 200
    assert good.json()["status"] == "success"
    assert len(good.json()["hash_sha256"]) == 64
    file_url = good.json()["file_url"]
    assert micro_clients["evidences"].get(file_url).status_code == 401
    downloaded = micro_clients["evidences"].get(file_url, headers=headers)
    assert downloaded.status_code == 200
    assert downloaded.content == PNG

    # Configurar URLs inter-servicios y enrutar httpx.AsyncClient hacia los TestClient reales
    monkeypatch.setenv("EVIDENCES_SERVICE_URL", "http://evidences-service.local")
    monkeypatch.setenv("NETWORK_SERVICE_URL", "http://network-service.local")

    class InterServiceAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def get(self, url: str, headers=None):
            if "evidences-service.local" in url:
                path = url.split("evidences-service.local", 1)[1]
                r = micro_clients["evidences"].get(path, headers=headers)
            elif "network-service.local" in url:
                path = url.split("network-service.local", 1)[1]
                r = micro_clients["network"].get(path, headers=headers)
            else:
                raise httpx.ConnectError("Unknown service")
            return httpx.Response(status_code=r.status_code, json=r.json())

    monkeypatch.setattr("httpx.AsyncClient", InterServiceAsyncClient)

    dossier = micro_clients["devices"].get("/api/v1/devices/QR-UIDA-PC-001/full-dossier", headers=headers)
    assert dossier.status_code == 200
    body = dossier.json()
    assert body["dispositivo"]["codigo_qr"] == "QR-UIDA-PC-001"
    assert body["total_evidencias"] == 1
    assert body["red_logistica"]["flujo_maximo_base_kg"] == pytest.approx(3100.0)
    assert body["service_status"] == {
        "devices-service": "ok",
        "evidences-service": "ok",
        "network-service": "ok",
    }


def test_custody_roles_delivery_and_dashboard(micro_clients):
    from datetime import datetime, timedelta, timezone
    from contextlib import closing

    with closing(sqlite3.connect(micro_clients["db_file"])) as db:
        db.execute("""INSERT INTO usuario(username,password_hash,role,activo)
                      SELECT 'tecnico',password_hash,'ROL_TECNICO',1 FROM usuario WHERE id_usuario=1""")
        db.commit()
    admin = {"Authorization": "Bearer " + _login(micro_clients["auth"])}
    tech = {"Authorization": "Bearer " + _login(micro_clients["auth"], "tecnico")}
    client = micro_clients["devices"]
    root = "/api/v1/devices"
    qr = "1"  # collision with the internal ID of the first seeded device
    device = dict(codigo_qr=qr, id_modelo=1, id_condicion=1, peso_kg=5, id_centro_inicial=1,
                  modelo="Prueba", categoria="Computadoras")
    assert client.post(root, headers=admin, json=dict(device, codigo_qr="../")).status_code == 422
    assert client.post(root, headers=admin, json=device).status_code == 201
    assert client.get(root + "/1", headers=admin).json()["codigo_qr"] == qr
    assert client.get(root + "/id/1", headers=admin).json()["codigo_qr"] != qr
    target = dict(codigo_qr=qr, observaciones="Recepción conforme", id_tipo_destino=1, entidad_receptora="Laboratorio", certificado_numero="TEST",
                  fecha_entrega=datetime.now(timezone(timedelta(hours=-5))).date().isoformat())
    assert client.post(root + "/final-destination", headers=admin, json=target).status_code == 409
    assert client.post(root + "/" + qr + "/transition-state", headers=admin,
                       json=dict(id_estado_nuevo=7, observacion="cierre")).status_code == 409
    evaluation = dict(codigo_qr=qr, encendido="OK", operacion="qa-operacion-01", id_clasificacion=4, aprobado_reutilizacion=True,
                      diagnostico_funcional="Sin arranque", diagnostico_estetico="Desgaste")
    assert client.post(root + "/evaluations", headers=admin, json=evaluation).status_code == 403
    assert client.post(root + "/evaluations", headers=tech, json=evaluation).status_code == 400
    failed_boot = dict(evaluation, id_clasificacion=1, encendido="NO_POWER")
    assert client.post(root + "/evaluations", headers=tech, json=failed_boot).status_code == 400
    evaluation.update(aprobado_reutilizacion=False, pieza="Memoria", estado_pieza="Operativa")
    route = root + "/evaluations"
    assert client.post(route, headers=tech, json=dict(evaluation, estado_pieza=None)).status_code == 422
    for _ in range(2):
        assert client.post(route, headers=tech, json=evaluation).status_code == 201
    assert client.post(route, headers=tech, json=dict(evaluation, pieza="Pantalla")).status_code == 409
    dossier = client.get(root + "/" + qr, headers=admin).json()
    assert len(dossier["historial"]) == 2
    assert dossier["evaluacion"]["pieza"] == "Memoria"
    assert dossier["evaluacion"]["estado_pieza"] == "Operativa"
    movement = dict(origen=1, destino=2, transportista="Prueba", codigos=[qr])
    assert client.post(root + "/movements", headers=admin, json=movement).status_code == 409
    image = {"file": ("test.png", PNG, "image/png")}
    upload = micro_clients["evidences"].post("/api/v1/evidences/upload/" + qr, files=image, headers=admin)
    assert upload.status_code == 200, upload.text
    assert client.post(root + "/final-destination", headers=admin, json=target).status_code == 409
    target["id_tipo_destino"] = 2
    trip = client.post(root + "/movements", headers=admin, json=movement)
    assert trip.status_code == 201, trip.text
    assert client.post(root + "/movements", headers=admin, json=movement).status_code == 409
    assert client.post(root + "/final-destination", headers=admin, json=target).status_code == 409
    delivery = root + "/movements/" + str(trip.json()["id_movimiento"]) + "/deliver"
    assert client.post(delivery, headers=admin).status_code == 200
    assert client.post(delivery, headers=admin).status_code == 409
    assert client.post(root + "/final-destination", headers=admin,
                       json=dict(target, observaciones="   ")).status_code == 422
    photo = next(micro_clients["storage"].rglob("*.png"))
    photo.write_bytes(b"ilegible")
    assert client.post(root + "/final-destination", headers=admin, json=target).status_code == 409
    photo.write_bytes(PNG)
    assert client.post(root + "/final-destination", headers=admin, json=target).status_code == 200
    assert client.post(root + "/final-destination", headers=admin, json=target).status_code == 409
    saved = client.get(root + "/" + qr, headers=admin).json()
    assert saved["id_centro_actual"] == 2
    assert saved["destino"]["certificado_numero"] == "TEST"
    assert saved["evaluacion"]["id_tecnico"] == 3
    assert saved["historial"][-1]["id_estado"] == 7
    stats = client.get(root + "/stats/dashboard", headers=admin).json()
    assert stats["total_dispositivos"] == 5
    assert stats["tasa_reciclaje_pct"] == 20
    assert stats["tasa_reutilizacion_pct"] == 0
    assert stats["distribucion_categorias"]["Computadoras"] == 1


def test_inventory_empty_and_rollback(micro_clients):
    from contextlib import closing

    headers = {"Authorization": "Bearer " + _login(micro_clients["auth"])}
    client = micro_clients["devices"]
    root = "/api/v1/devices"
    with closing(sqlite3.connect(micro_clients["db_file"])) as db:
        db.execute("UPDATE dispositivo SET activo=0")
        db.commit()
        stats = client.get(root + "/stats/dashboard", headers=headers).json()
        assert stats["total_dispositivos"] == stats["total_kg"] == 0
        assert stats["distribucion_estados"] == stats["distribucion_categorias"] == {}
        db.execute("UPDATE dispositivo SET activo=1 WHERE id_dispositivo IN (1,2)")
        db.execute("""INSERT INTO evidencia(id_dispositivo,id_usuario,s3_key,nombre_archivo_original,formato_mime,peso_bytes)
                      SELECT id_dispositivo,1,codigo_qr,'prueba.png','image/png',20 FROM dispositivo WHERE activo=1""")
        db.execute("UPDATE arista_red SET capacidad_max_kg=10")
        db.commit()
        body = dict(origen=1, destino=2, transportista="Test", codigos=["QR-UIDA-PC-001","QR-UIDA-PC-002"])
        assert client.post(root + "/movements", headers=headers, json=body).status_code == 409
        db.execute("UPDATE arista_red SET capacidad_max_kg=100")
        db.commit()
        trip = client.post(root + "/movements", headers=headers, json=body)
        assert trip.status_code == 201
        db.execute("UPDATE dispositivo SET activo=0 WHERE id_dispositivo=2")
        db.commit()
        delivery = root + "/movements/" + str(trip.json()["id_movimiento"]) + "/deliver"
        assert client.post(delivery, headers=headers).status_code == 409
        assert db.execute("SELECT id_centro_actual FROM dispositivo WHERE id_dispositivo=1").fetchone() == (1,)
        assert db.execute("SELECT fecha_entrega FROM movimiento").fetchone() == (None,)


def test_profile_persistence_and_password_revocation(micro_clients):
    auth_client = micro_clients["auth"]
    headers = {"Authorization": "Bearer " + _login(auth_client)}
    me = "/api/v1/auth/me"
    change = "/api/v1/auth/password"
    profile = dict(nombres="  Lucía ", apellidos="Prueba", correo="eco@example.org",
                   telefono="+593999111222", direccion="Quito")
    assert auth_client.post(me, headers=headers, json=dict(profile, nombres="  ")).status_code == 422
    assert auth_client.post(me, headers=headers, json=dict(profile, telefono="abc")).status_code == 422
    assert auth_client.post(me, headers=headers, json=profile).status_code == 200
    new = TEST_PASSWORD + "v5"
    error = auth_client.post(change, headers=headers, json=dict(actual="incorrecta", nueva=new))
    assert error.status_code == 400
    assert auth_client.get(me, headers=headers).json()["nombres"] == "Lucía"
    assert auth_client.post(change, headers=headers, json=dict(actual=TEST_PASSWORD, nueva=new)).status_code == 200
    assert auth_client.get(me, headers=headers).status_code == 401
    assert micro_clients["devices"].get("/api/v1/devices", headers=headers).status_code == 401
    login = "/api/v1/auth/login"
    assert auth_client.post(login, data=dict(username="admin_sys", password=TEST_PASSWORD)).status_code == 401
    fresh = auth_client.post(login, data=dict(username="admin_sys", password=new)).json()["access_token"]
    saved = auth_client.get(me, headers={"Authorization": "Bearer " + fresh}).json()
    assert saved["nombres"] == "Lucía" and saved["telefono"] == profile["telefono"]


def test_web_validation_and_stale_edit(micro_clients):
    client = micro_clients["devices"]
    headers = {"Authorization": "Bearer " + _login(micro_clients["auth"])}
    root = "/api/v1/devices"
    qr = "QA-EDIT"
    url = root + "/" + qr
    device = dict(codigo_qr=qr, id_modelo=1, id_condicion=1, peso_kg=2.45, id_centro_inicial=1)
    assert client.post(root, headers=headers, json=device).status_code == 201
    current = client.get(url, headers=headers).json()
    assert current["numero_serie"] is None
    revision = current["revision"]
    assert client.patch(url, headers=headers, json=dict(revision=revision, peso_kg=301)).status_code == 422
    assert client.patch(url, headers=headers, json=dict(revision=revision, peso_kg=4.36)).status_code == 200
    stale = client.patch(url, headers=headers, json=dict(revision=revision, observaciones="Otra edición"))
    assert stale.status_code == 409
    saved = client.get(url, headers=headers).json()
    assert saved["peso_kg"] == 4.36 and saved["revision"] == revision + 1
    assert saved["observaciones"] != "Otra edición"
    assert client.post(root + "/batches", headers=headers,
                       json=dict(codigo_lote="  ", cantidad_declarada=1)).status_code == 422
    assert client.post(url + "/transition-state", headers=headers,
                       json=dict(id_estado_nuevo=2, observacion="   ")).status_code == 422
    upload = micro_clients["evidences"].post("/api/v1/evidences/upload/" + qr, headers=headers,
                                           files={"file": ("foto.png", PNG[:18], "image/png")})
    assert upload.status_code == 422
    assert not client.get(url, headers=headers).json()["tiene_foto"]


def test_security_hardening_pdf_sod_logout_rate_limit_and_validation(micro_clients, monkeypatch):
    from contextlib import closing
    from datetime import datetime, timedelta, timezone

    with closing(sqlite3.connect(micro_clients["db_file"])) as db:
        db.execute(
            """INSERT INTO usuario(username,password_hash,role,activo)
               SELECT 'auditor_qa',password_hash,'ROL_AUDITOR',1 FROM usuario WHERE id_usuario=1"""
        )
        db.execute(
            """INSERT INTO usuario(username,password_hash,role,activo)
               SELECT 'tecnico_qa',password_hash,'ROL_TECNICO',1 FROM usuario WHERE id_usuario=1"""
        )
        db.commit()

    auth_c = micro_clients["auth"]
    dev_c = micro_clients["devices"]
    ev_c = micro_clients["evidences"]

    admin_tok = _login(auth_c, "admin_sys")
    auditor_tok = _login(auth_c, "auditor_qa")
    tech_tok = _login(auth_c, "tecnico_qa")
    admin_h = {"Authorization": f"Bearer {admin_tok}"}
    auditor_h = {"Authorization": f"Bearer {auditor_tok}"}
    tech_h = {"Authorization": f"Bearer {tech_tok}"}

    # SEC-07: Rango inválido en id_modelo / id_condicion rechazado con 422
    bad_dev = dev_c.post(
        "/api/v1/devices",
        headers=admin_h,
        json={"codigo_qr": "QR-SEC-BAD", "id_modelo": -5, "id_condicion": 99, "peso_kg": 1.5, "id_centro_inicial": 1},
    )
    assert bad_dev.status_code == 422

    # SEC-04: Baja lógica con motivo de solo espacios rechazada con 422
    assert (
        dev_c.post(
            "/api/v1/devices",
            headers=admin_h,
            json={"codigo_qr": "QR-SEC-01", "id_modelo": 1, "id_condicion": 1, "peso_kg": 2.0, "id_centro_inicial": 1},
        ).status_code
        == 201
    )
    assert dev_c.request("DELETE", "/api/v1/devices/QR-SEC-01", headers=admin_h, json={"motivo": "   "}).status_code == 422

    # SEC-01: PDF falso o con /JavaScript rechazado; PDF válido se sirve como attachment + sandbox
    assert (
        ev_c.post(
            "/api/v1/evidences/upload/QR-SEC-01",
            headers=admin_h,
            files={"file": ("xss.pdf", b"<script>alert(1)</script>", "application/pdf")},
        ).status_code
        == 422
    )
    js_pdf = b"%PDF-1.4\n1 0 obj<</OpenAction<</S/JavaScript/JS(app.alert(1))>>>>endobj\n%%EOF"
    assert (
        ev_c.post(
            "/api/v1/evidences/upload/QR-SEC-01",
            headers=admin_h,
            files={"file": ("evil.pdf", js_pdf, "application/pdf")},
        ).status_code
        == 422
    )
    valid_pdf = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF"
    up_pdf = ev_c.post(
        "/api/v1/evidences/upload/QR-SEC-01",
        headers=admin_h,
        files={"file": ("acta.pdf", valid_pdf, "application/pdf")},
    )
    assert up_pdf.status_code == 200
    dl_pdf = ev_c.get(up_pdf.json()["file_url"], headers=admin_h)
    assert dl_pdf.status_code == 200
    assert dl_pdf.headers.get("content-disposition") == "attachment"
    assert "sandbox" in (dl_pdf.headers.get("content-security-policy") or "")

    # SEC-03: Segregación de funciones para ROL_AUDITOR (solo lectura en cierres y sin borrar evidencias)
    up_png = ev_c.post(
        "/api/v1/evidences/upload/QR-SEC-01",
        headers=admin_h,
        files={"file": ("foto.png", PNG, "image/png")},
    )
    assert up_png.status_code == 200
    assert (
        dev_c.post(
            "/api/v1/devices/evaluations",
            headers=tech_h,
            json={
                "codigo_qr": "QR-SEC-01",
                "encendido": "OK",
                "operacion": "sec-eval-0001",
                "id_clasificacion": 1,
                "aprobado_reutilizacion": True,
                "diagnostico_funcional": "Operativo",
                "diagnostico_estetico": "Bueno",
            },
        ).status_code
        == 201
    )
    assert (
        dev_c.post(
            "/api/v1/devices/final-destination",
            headers=auditor_h,
            json={
                "codigo_qr": "QR-SEC-01",
                "id_tipo_destino": 1,
                "entidad_receptora": "Fundación",
                "certificado_numero": "ACT-SEC-01",
                "fecha_entrega": datetime.now(timezone(timedelta(hours=-5))).date().isoformat(),
                "observaciones": "Intento auditor",
            },
        ).status_code
        == 403
    )
    ev_id = ev_c.get("/api/v1/evidences/list/QR-SEC-01", headers=auditor_h).json()["evidencias"][0]["id_evidencia"]
    assert ev_c.delete(f"/api/v1/evidences/{ev_id}", headers=auditor_h).status_code == 403

    # SEC-06: Logout revoca el token JWT inmediatamente
    assert auth_c.post("/api/v1/auth/logout", headers=auditor_h).status_code == 200
    assert auth_c.get("/api/v1/auth/me", headers=auditor_h).status_code == 401
    assert dev_c.get("/api/v1/devices", headers=auditor_h).status_code == 401

    # SEC-05: Bloqueo temporal tras 5 intentos fallidos de login (429 + Retry-After)
    monkeypatch.setenv("LOGIN_MAX_FAILED_ATTEMPTS", "5")
    monkeypatch.setenv("LOGIN_WINDOW_SECONDS", "60")
    for _ in range(5):
        r = auth_c.post("/api/v1/auth/login", data={"username": "auditor_qa", "password": "wrong"})
        assert r.status_code == 401
    blocked = auth_c.post("/api/v1/auth/login", data={"username": "auditor_qa", "password": TEST_PASSWORD})
    assert blocked.status_code == 429
    assert int(blocked.headers.get("retry-after", "0")) >= 1


@pytest.mark.parametrize(
    ("reg_utc", "now_utc", "delivery_date", "expected_status"),
    [
        ("2026-12-13 23:59:00", "2026-12-13 23:59:00", "2026-12-14", 422),  # 18:59 EC -> mañana rechazada
        ("2026-12-14 00:00:00", "2026-12-14 00:00:00", "2026-12-13", 200),  # 19:00 EC -> hoy EC aceptada
        ("2026-12-14 00:00:00", "2026-12-14 00:00:00", "2026-12-14", 422),  # 19:00 EC -> mañana rechazada
        ("2026-12-14 04:59:00", "2026-12-14 04:59:00", "2026-12-14", 422),  # 23:59 EC -> mañana rechazada
        ("2026-12-14 05:00:00", "2026-12-14 05:00:00", "2026-12-14", 200),  # 00:00 EC -> día nuevo aceptado
    ],
)
def test_final_destination_ecuador_timezone_boundaries(micro_clients, monkeypatch, reg_utc, now_utc, delivery_date, expected_status):
    from contextlib import closing
    from datetime import datetime, timezone

    with closing(sqlite3.connect(micro_clients["db_file"])) as db:
        db.execute(
            """INSERT INTO usuario(username,password_hash,role,activo)
               SELECT 'tecnico_tz',password_hash,'ROL_TECNICO',1 FROM usuario WHERE id_usuario=1"""
        )
        db.commit()

    admin_h = {"Authorization": f"Bearer {_login(micro_clients['auth'], 'admin_sys')}"}
    tech_h = {"Authorization": f"Bearer {_login(micro_clients['auth'], 'tecnico_tz')}"}
    dev_c = micro_clients["devices"]
    qr = "QR-EC-TZ-01"

    assert (
        dev_c.post(
            "/api/v1/devices",
            headers=admin_h,
            json={"codigo_qr": qr, "id_modelo": 1, "id_condicion": 1, "peso_kg": 2.0, "id_centro_inicial": 1},
        ).status_code
        == 201
    )
    assert (
        micro_clients["evidences"]
        .post(f"/api/v1/evidences/upload/{qr}", headers=admin_h, files={"file": ("foto.png", PNG, "image/png")})
        .status_code
        == 200
    )
    assert (
        dev_c.post(
            "/api/v1/devices/evaluations",
            headers=tech_h,
            json={
                "codigo_qr": qr,
                "encendido": "OK",
                "operacion": "tz-eval-boundary-01",
                "id_clasificacion": 1,
                "aprobado_reutilizacion": True,
                "diagnostico_funcional": "OK",
                "diagnostico_estetico": "OK",
            },
        ).status_code
        == 201
    )

    with closing(sqlite3.connect(micro_clients["db_file"])) as db:
        db.execute("UPDATE dispositivo SET fecha_registro = ? WHERE codigo_qr = ?", (reg_utc, qr))
        db.commit()

    frozen_utc = datetime.fromisoformat(now_utc).replace(tzinfo=timezone.utc)
    monkeypatch.setattr(sys.modules["ecoraee_devices_svc_main"], "_now_utc", lambda: frozen_utc)

    res = dev_c.post(
        "/api/v1/devices/final-destination",
        headers=admin_h,
        json={
            "codigo_qr": qr,
            "id_tipo_destino": 1,
            "entidad_receptora": "Fundación Ecuador",
            "certificado_numero": "ACTA-TZ-01",
            "fecha_entrega": delivery_date,
            "observaciones": "Prueba frontera horaria Ecuador",
        },
    )
    assert res.status_code == expected_status
