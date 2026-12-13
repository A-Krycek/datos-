from pathlib import Path

from microservices.shared.config import load_settings


def apply(conn):
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS arista_red (
            codigo_origen VARCHAR(80) NOT NULL,
            codigo_destino VARCHAR(80) NOT NULL,
            capacidad_max_kg NUMERIC(14, 2) NOT NULL CHECK (capacidad_max_kg >= 0),
            limite_contingencia_kg NUMERIC(14, 2) CHECK (limite_contingencia_kg >= 0),
            activa INTEGER NOT NULL DEFAULT 1 CHECK (activa IN (0, 1)),
            es_ejemplo INTEGER NOT NULL DEFAULT 0 CHECK (es_ejemplo IN (0, 1)),
            PRIMARY KEY (codigo_origen, codigo_destino),
            CHECK (codigo_origen <> codigo_destino)
        )
    """)
    # Stop before registering v003 if a manually installed table has a different contract.
    cursor.execute("""
        SELECT codigo_origen, codigo_destino, capacidad_max_kg, limite_contingencia_kg,
               activa, es_ejemplo FROM arista_red WHERE 1 = 0
    """)
    if load_settings().ENVIRONMENT.lower() in {"development", "test"}:
        cursor.execute(Path(__file__).with_name("campus_ejemplo.sql").read_text(encoding="utf-8"))
