import importlib.util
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

TEST_PASSWORD = "Test-Integration-Password-2026!"


def _load_service_app(service_dir: str, module_alias: str):
    main_path = ROOT_DIR / "microservices" / service_dir / "app" / "main.py"
    spec = importlib.util.spec_from_file_location(module_alias, main_path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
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
        json={"id_estado_nuevo": 3, "observacion": "Evaluado en Lab-300"},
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
        files={"file": ("foto.png", io.BytesIO(b"\x89PNG\r\n\x1a\nfake-png-bytes"), "image/png")},
        headers=headers,
    )
    assert good.status_code == 200
    assert good.json()["status"] == "success"
    assert len(good.json()["hash_sha256"]) == 64
    file_url = good.json()["file_url"]
    assert micro_clients["evidences"].get(file_url).status_code == 401
    downloaded = micro_clients["evidences"].get(file_url, headers=headers)
    assert downloaded.status_code == 200
    assert downloaded.content == b"\x89PNG\r\n\x1a\nfake-png-bytes"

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
