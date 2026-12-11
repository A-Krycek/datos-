from microservices.shared.database import is_postgres

# Identifier constants are defined by the schema. Values supplied by users never enter DDL.
RELATIONS = (
    ("dispositivo", "id_lote", "lote", "id_lote"),
    ("dispositivo", "id_centro_actual", "centro_acopio", "id_centro"),
    ("historial_estado", "id_dispositivo", "dispositivo", "id_dispositivo"),
    ("historial_estado", "id_estado", "estado_dispositivo", "id_estado"),
    ("usuario", "role", "rol_sistema", "codigo"),
    ("historial_estado", "id_usuario", "usuario", "id_usuario"),
    ("evaluacion_tecnica", "id_dispositivo", "dispositivo", "id_dispositivo"),
    ("destino_final", "id_dispositivo", "dispositivo", "id_dispositivo"),
    ("evidencia", "id_dispositivo", "dispositivo", "id_dispositivo"),
    ("evidencia", "id_usuario", "usuario", "id_usuario"),
)


def apply(conn):
    if not is_postgres():
        return  # SQLite is used by the historical, in-process test fixtures.
    cursor = conn.cursor()
    states = ("REGISTRADO", "RECOLECTADO", "EVALUADO", "EN_REACONDICIONAMIENTO",
              "LISTO_DONACION", "TRANSFERIDO_RECICLAJE", "TRAZABILIDAD_CERRADA", "BAJA_TECNICA")
    for identifier, code in enumerate(states, 1):
        cursor.execute("INSERT INTO estado_dispositivo (id_estado, codigo, nombre, es_terminal) "
                       "VALUES (?, ?, ?, ?) ON CONFLICT (id_estado) DO NOTHING",
                       (identifier, code, code, int(identifier >= 7)))
        cursor.execute("SELECT codigo FROM estado_dispositivo WHERE id_estado = ?", (identifier,))
        if cursor.fetchone()["codigo"] != code:
            raise ValueError(f"Revisar estado existente {identifier} antes de asociar {code}")
    cursor.execute("SELECT setval(pg_get_serial_sequence('estado_dispositivo', 'id_estado'), "
                   "GREATEST((SELECT MAX(id_estado) FROM estado_dispositivo), "
                   "(SELECT pg_sequence_last_value(pg_get_serial_sequence('estado_dispositivo','id_estado')::regclass))))")
    for role in ("ADMIN", "OPERADOR", "TECNICO", "LOGISTICA", "AUDITOR", "VISITANTE"):
        cursor.execute("INSERT INTO rol_sistema (codigo, nombre) VALUES (?, ?) ON CONFLICT (codigo) DO NOTHING",
                       ("ROL_" + role, role))
    for table, column, parent, key in RELATIONS:
        name = f"fk_{table}_{column}"
        cursor.execute(f"ALTER TABLE {table} ADD CONSTRAINT {name} FOREIGN KEY ({column}) "
                       f"REFERENCES {parent} ({key}) NOT VALID")
        cursor.execute(f"SELECT DISTINCT child.{column} FROM {table} child "
                       f"LEFT JOIN {parent} parent ON parent.{key} = child.{column} "
                       f"WHERE child.{column} IS NOT NULL AND parent.{key} IS NULL LIMIT 20")
        missing = [row[column] for row in cursor.fetchall()]
        if missing:
            raise ValueError(f"{table}.{column}: referencias sin correspondencia en {parent}: {missing}")
        cursor.execute(f"ALTER TABLE {table} VALIDATE CONSTRAINT {name}")
