"""Run only from the privileged ECS migration task, after schema creation."""
from microservices.shared.database import get_connection


def provision():
    conn = get_connection()
    try:
        cur = conn.cursor()
        for role in ("eco_auth", "eco_devices", "eco_evidences", "eco_network"):
            cur.execute("SELECT 1 FROM pg_roles WHERE rolname = ?", (role,))
            if not cur.fetchone():
                cur.execute(f"CREATE ROLE {role} LOGIN")
            cur.execute(f"GRANT rds_iam TO {role}")
            cur.execute(f"GRANT USAGE ON SCHEMA public TO {role}")
        cur.execute("GRANT SELECT ON usuario TO eco_auth")
        cur.execute("GRANT UPDATE (nombres,apellidos,correo,telefono,direccion,password_hash,version_sesion) ON usuario TO eco_auth")
        cur.execute("GRANT SELECT (id_usuario,activo,version_sesion) ON usuario TO eco_devices,eco_network,eco_evidences")
        cur.execute("GRANT INSERT (username, password_hash, role) ON usuario TO eco_auth")
        cur.execute("GRANT USAGE ON SEQUENCE usuario_id_usuario_seq TO eco_auth")
        cur.execute("GRANT SELECT ON arista_red TO eco_network")
        cur.execute("GRANT SELECT ON centro_acopio, arista_red, evidencia TO eco_devices")
        cur.execute("GRANT SELECT, INSERT ON lote, evaluacion_tecnica, destino_final, detalle_movimiento TO eco_devices")
        cur.execute("GRANT SELECT, INSERT, UPDATE ON dispositivo, historial_estado, movimiento TO eco_devices")
        cur.execute("GRANT SELECT ON dispositivo, detalle_movimiento, destino_final TO eco_evidences")
        cur.execute("GRANT SELECT, INSERT, DELETE ON evidencia TO eco_evidences")
        cur.execute("GRANT INSERT ON auditoria_eventos TO eco_devices, eco_evidences")
        for table, column, role in (
            ("lote", "id_lote", "eco_devices"), ("evaluacion_tecnica", "id_evaluacion", "eco_devices"),
            ("destino_final", "id_destino", "eco_devices"), ("dispositivo", "id_dispositivo", "eco_devices"),
            ("historial_estado", "id_historial", "eco_devices"), ("movimiento", "id_movimiento", "eco_devices"),
            ("evidencia", "id_evidencia", "eco_evidences"),
            ("auditoria_eventos", "id_evento", "eco_devices, eco_evidences"),
        ):
            cur.execute(f"GRANT USAGE ON SEQUENCE {table}_{column}_seq TO {role}")
        conn.commit()
    finally:
        conn.close()
