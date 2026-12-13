from microservices.shared.database import is_postgres
from microservices.shared.config import load_settings


def apply(conn):
    cur = conn.cursor()
    for table, definition in (
        ("dispositivo", "categoria VARCHAR(100)"),
        ("dispositivo", "modelo VARCHAR(160)"),
        ("dispositivo", "specs TEXT"),
        ("lote", "generador_nombre VARCHAR(160)"),
        ("lote", "centro_nombre VARCHAR(160)"),
        ("evaluacion_tecnica", "id_tecnico INTEGER REFERENCES usuario(id_usuario)"),
        ("centro_acopio", "nodo_logistico VARCHAR(80)"),
    ):
        cur.execute(f"ALTER TABLE {table} ADD COLUMN {definition}")
    cur.execute("CREATE UNIQUE INDEX centro_nodo_unico ON centro_acopio(nodo_logistico)")
    serial = "SERIAL" if is_postgres() else "INTEGER"
    cur.execute(f"""CREATE TABLE movimiento (
        id_movimiento {serial} PRIMARY KEY,
        codigo VARCHAR(40) NOT NULL UNIQUE,
        origen INTEGER NOT NULL REFERENCES centro_acopio(id_centro),
        destino INTEGER NOT NULL REFERENCES centro_acopio(id_centro),
        transportista VARCHAR(150) NOT NULL,
        responsable INTEGER NOT NULL REFERENCES usuario(id_usuario),
        fecha_salida TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
        fecha_entrega TIMESTAMP,
        receptor INTEGER REFERENCES usuario(id_usuario),
        semana DATE NOT NULL,
        observaciones TEXT,
        CHECK (origen <> destino),
        CHECK ((fecha_entrega IS NULL) = (receptor IS NULL))
    )""")
    cur.execute("""CREATE TABLE detalle_movimiento (
        id_movimiento INTEGER NOT NULL REFERENCES movimiento(id_movimiento),
        numero_linea INTEGER NOT NULL CHECK (numero_linea > 0),
        id_dispositivo INTEGER NOT NULL REFERENCES dispositivo(id_dispositivo),
        peso_kg DOUBLE PRECISION NOT NULL CHECK (peso_kg > 0),
        id_evidencia INTEGER NOT NULL REFERENCES evidencia(id_evidencia),
        PRIMARY KEY (id_movimiento, numero_linea),
        UNIQUE (id_movimiento, id_dispositivo)
    )""")
    cur.execute("CREATE INDEX detalle_equipo ON detalle_movimiento(id_dispositivo)")
    cur.execute("CREATE INDEX recorrido_semanal ON movimiento(origen, destino, semana)")
    # Only the original synthetic centers in a local teaching installation.
    if load_settings().ENVIRONMENT.lower() in {"development", "test"}:
        for center, node in [("CEN-NORTE-01", "CAMPUS_MATRIZ"), ("CEN-SUR-02", "TALLER_LAB300"),
                             ("CEN-GYE-01", "GESTOR_RECICLAJE")]:
            cur.execute("UPDATE centro_acopio SET nodo_logistico = ? WHERE codigo_centro = ?", (node, center))
