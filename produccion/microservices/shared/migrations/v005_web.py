"""Preserve earlier records while enforcing validation on subsequent writes."""
from microservices.shared.database import is_postgres


def apply(conn):
    cur = conn.cursor()
    for field in ("nombres", "apellidos", "correo", "telefono", "direccion"):
        cur.execute(f"ALTER TABLE usuario ADD COLUMN {field} TEXT")
    cur.execute("ALTER TABLE usuario ADD COLUMN version_sesion INTEGER NOT NULL DEFAULT 0")
    cur.execute("ALTER TABLE dispositivo ADD COLUMN revision INTEGER NOT NULL DEFAULT 1")
    for field in ("encendido", "pieza", "estado_pieza", "operacion"):
        cur.execute(f"ALTER TABLE evaluacion_tecnica ADD COLUMN {field} TEXT")
    cur.execute("CREATE UNIQUE INDEX evaluacion_operacion ON evaluacion_tecnica(id_tecnico,operacion)")
    if is_postgres():
        cur.execute("ALTER TABLE lote ADD CONSTRAINT lote_codigo_presente CHECK (trim(codigo_lote) <> '') NOT VALID")
    else:
        for action in ("INSERT", "UPDATE"):
            cur.execute(f"""CREATE TRIGGER codigo_lote_{action} BEFORE {action} ON lote
                            WHEN trim(NEW.codigo_lote) = '' BEGIN
                            SELECT RAISE(ABORT, 'Código de lote vacío'); END""")
