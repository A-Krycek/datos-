import io
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


TEST_PASSWORD = "test-password-only"


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "ecoraee_test.db"
    monkeypatch.setenv("ENVIRONMENT", "testing")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path.as_posix()}")
    monkeypatch.setenv("SECRET_KEY", "testing-secret-key-that-is-long-enough-123456")
    monkeypatch.setenv("S3_BUCKET_NAME", "test-bucket")

    from backend.app.main import app
    from backend.app.database import get_connection
    from backend.app.security import get_password_hash

    with TestClient(app) as test_client:
        db = get_connection()
        try:
            cursor = db.cursor()
            cursor.execute(
                """INSERT INTO usuario (id_usuario, username, password_hash, role, activo)
                   VALUES (?, ?, ?, ?, 1)""",
                (1, "admin_sys", get_password_hash(TEST_PASSWORD), "ROL_ADMIN"),
            )
            cursor.execute(
                """INSERT INTO usuario (id_usuario, username, password_hash, role, activo)
                   VALUES (?, ?, ?, ?, 1)""",
                (2, "operador_carlos", get_password_hash(TEST_PASSWORD), "ROL_OPERADOR"),
            )
            db.commit()
        finally:
            db.close()
        yield test_client


def login(client, username="admin_sys"):
    response = client.post("/api/v1/auth/login", data={"username": username, "password": TEST_PASSWORD})
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def test_api_plan_cp01_to_cp16(client):
    token = login(client)
    headers = {"Authorization": f"Bearer {token}"}

    assert client.get("/health").status_code == 200
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 200

    listed = client.get("/api/v1/devices", headers=headers)
    assert listed.status_code == 200 and isinstance(listed.json(), list)
    page = client.get("/api/v1/devices?paginated=true&limit=2&offset=0", headers=headers)
    assert page.status_code == 200
    assert {"items", "total", "limit", "offset"}.issubset(page.json())

    qr = "QR-TEST-PYTEST"
    payload = {
        "codigo_qr": qr,
        "numero_serie": "SN-TEST-8899",
        "id_modelo": 1,
        "id_lote": 1,
        "id_condicion": 1,
        "peso_kg": 6.75,
        "observaciones": "Equipo de prueba",
        "id_centro_inicial": 1,
    }
    created = client.post("/api/v1/devices", json=payload, headers=headers)
    assert created.status_code == 201
    device_id = created.json()["id_dispositivo"]
    assert created.headers["Location"] == f"/api/v1/devices/{device_id}"
    assert client.post("/api/v1/devices", json=payload, headers=headers).status_code == 409
    assert client.get(f"/api/v1/devices/id/{device_id}", headers=headers).status_code == 200
    assert client.get("/api/v1/devices/id/999999", headers=headers).status_code == 404
    assert client.get(f"/api/v1/devices/{qr}", headers=headers).status_code == 200
    trace = client.get(f"/api/v1/devices/{qr}/traceability", headers=headers)
    assert trace.status_code == 200 and trace.json()["total_eventos"] >= 1
    patched = client.patch(f"/api/v1/devices/{device_id}", json={"peso_kg": 7.1}, headers=headers)
    assert patched.status_code == 200 and patched.json()["peso_kg"] == pytest.approx(7.1)
    assert client.patch(f"/api/v1/devices/{device_id}", json={}, headers=headers).status_code == 422
    assert client.delete(f"/api/v1/devices/{qr}", headers=headers).status_code == 204
    assert client.get(f"/api/v1/devices/{qr}", headers=headers).json()["activo"] is False
    assert client.get("/api/v1/network/optimize-flow?escenario=BASE", headers=headers).status_code == 200


def test_invalid_credentials_are_rejected(client):
    response = client.post("/api/v1/auth/login", data={"username": "admin_sys", "password": "admin123"})
    assert response.status_code == 401


def test_tampered_token_is_rejected(client):
    token = login(client)
    response = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}tampered"})
    assert response.status_code == 401


def test_role_without_permission_gets_403(client):
    token = login(client, "operador_carlos")
    response = client.post(
        "/api/v1/devices/evaluations",
        json={
            "codigo_qr": "QR-UIDA-PC-001",
            "id_clasificacion": 1,
            "diagnostico_funcional": "ok",
            "diagnostico_estetico": "ok",
            "aprobado_reutilizacion": True,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


def test_invalid_evidence_is_rejected_before_s3(client):
    token = login(client)
    response = client.post(
        "/api/v1/evidences/upload/QR-UIDA-PC-001",
        files={"file": ("malware.txt", io.BytesIO(b"not an image"), "text/plain")},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 415


def test_cors_rejects_untrusted_origin(client):
    response = client.options(
        "/api/v1/auth/login",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "POST"},
    )
    assert response.headers.get("access-control-allow-origin") != "https://evil.example"
