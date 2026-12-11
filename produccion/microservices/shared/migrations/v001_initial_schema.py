from microservices.shared.config import load_settings
from microservices.shared.database import AdaptableCursor, AdaptableConnection, is_postgres


def _seed_initial_catalogs(cursor: AdaptableCursor, conn: AdaptableConnection) -> None:
    cursor.execute("SELECT COUNT(*) as total FROM centro_acopio")
    row = cursor.fetchone()
    total = row["total"] if isinstance(row, dict) else row[0]
    if total == 0:
        cursor.executescript(
            """
            INSERT INTO centro_acopio (codigo_centro, nombre, direccion, capacidad_max_unidades, capacidad_max_kg, activo) VALUES
            ('CEN-NORTE-01', 'Centro de Acopio Norte (Quito)', 'Av. Galo Plaza Lasso y Capitán Ramón Borja', 1500, 7500.0, 1),
            ('CEN-SUR-02', 'Centro de Acopio Sur (Quito)', 'Av. Maldonado y Morán Valverde', 1200, 6000.0, 1),
            ('CEN-GYE-01', 'Centro de Acopio Guayaquil', 'Parque Industrial Inmaconsa', 2000, 10000.0, 1);

            INSERT INTO categoria_dispositivo (codigo, nombre, descripcion) VALUES
            ('CAT-PC', 'Computadoras y Laptops', 'Equipos informáticos principales'),
            ('CAT-MON', 'Monitores y Pantallas', 'Displays CRT, LCD y LED'),
            ('CAT-TEL', 'Teléfonos y Celulares', 'Dispositivos de comunicación móvil'),
            ('CAT-NET', 'Equipos de Telecomunicaciones', 'Routers, switches y antenas');

            INSERT INTO lote (codigo_lote, id_generador, cantidad_declarada, peso_declarado_kg, observaciones) VALUES
            ('LOT-2026-001', 1, 15, 120.5, 'Lote institucional de CPUs y periféricos dados de baja'),
            ('LOT-2026-002', 1, 8, 45.0, 'Monitores LED y teclados para despiece');

            INSERT INTO dispositivo (codigo_qr, numero_serie, id_modelo, id_lote, id_condicion, peso_kg, observaciones, id_centro_actual) VALUES
            ('QR-UIDA-PC-001', 'SN-DELL-9001', 1, 1, 1, 7.8, 'Equipo encendido sin disco duro', 1),
            ('QR-UIDA-PC-002', 'SN-HP-8002', 1, 1, 2, 8.2, 'Placa madre con condensadores inflados', 1),
            ('QR-UIDA-MON-003', 'SN-LG-7003', 2, 2, 1, 4.5, 'Monitor funcional pantalla limpia', 1),
            ('QR-UIDA-NET-004', 'SN-CISCO-6004', 4, 1, 1, 3.2, 'Switch 24 puertos funcional', 1);

            """
        )



def apply(conn):
    cursor = conn.cursor()
    if is_postgres():
        ddl = """
        CREATE TABLE IF NOT EXISTS rol_sistema (
            id_rol_sistema SERIAL PRIMARY KEY,
            codigo VARCHAR(30) UNIQUE NOT NULL,
            nombre VARCHAR(60) UNIQUE NOT NULL,
            descripcion VARCHAR(255)
        );
        CREATE TABLE IF NOT EXISTS usuario (
            id_usuario SERIAL PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            role VARCHAR(30) NOT NULL DEFAULT 'ROL_OPERADOR',
            activo INT DEFAULT 1,
            fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS categoria_dispositivo (
            id_categoria SERIAL PRIMARY KEY,
            codigo VARCHAR(30) UNIQUE NOT NULL,
            nombre VARCHAR(80) UNIQUE NOT NULL,
            descripcion VARCHAR(255)
        );
        CREATE TABLE IF NOT EXISTS centro_acopio (
            id_centro SERIAL PRIMARY KEY,
            codigo_centro VARCHAR(30) UNIQUE NOT NULL,
            nombre VARCHAR(120) NOT NULL,
            direccion VARCHAR(200) NOT NULL,
            capacidad_max_unidades INT DEFAULT 1000,
            capacidad_max_kg DOUBLE PRECISION DEFAULT 5000.0,
            activo INT DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS lote (
            id_lote SERIAL PRIMARY KEY,
            codigo_lote VARCHAR(30) UNIQUE NOT NULL,
            id_generador INT DEFAULT 1,
            cantidad_declarada INT NOT NULL,
            peso_declarado_kg DOUBLE PRECISION,
            observaciones TEXT,
            fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS estado_dispositivo (
            id_estado SERIAL PRIMARY KEY,
            codigo VARCHAR(30) UNIQUE NOT NULL,
            nombre VARCHAR(60) NOT NULL,
            es_terminal INT DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS dispositivo (
            id_dispositivo SERIAL PRIMARY KEY,
            codigo_qr VARCHAR(50) UNIQUE NOT NULL,
            numero_serie VARCHAR(50),
            id_modelo INT DEFAULT 1,
            id_lote INT,
            id_condicion INT DEFAULT 1,
            peso_kg DOUBLE PRECISION NOT NULL,
            observaciones TEXT,
            id_centro_actual INT DEFAULT 1,
            activo INT DEFAULT 1,
            fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS historial_estado (
            id_historial SERIAL PRIMARY KEY,
            id_dispositivo INT NOT NULL,
            numero_secuencia INT NOT NULL,
            id_estado INT NOT NULL,
            id_usuario INT DEFAULT 1,
            fecha_inicio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            fecha_fin TIMESTAMP,
            observacion TEXT
        );
        CREATE TABLE IF NOT EXISTS evaluacion_tecnica (
            id_evaluacion SERIAL PRIMARY KEY,
            id_dispositivo INT NOT NULL,
            id_clasificacion INT NOT NULL,
            diagnostico_funcional TEXT,
            diagnostico_estetico TEXT,
            aprobado_reutilizacion INT DEFAULT 0,
            fecha_evaluacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS destino_final (
            id_destino SERIAL PRIMARY KEY,
            id_dispositivo INT NOT NULL,
            id_tipo_destino INT NOT NULL,
            entidad_receptora VARCHAR(120) NOT NULL,
            certificado_numero VARCHAR(60) NOT NULL,
            fecha_entrega TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            observaciones TEXT
        );
        CREATE TABLE IF NOT EXISTS evidencia (
            id_evidencia SERIAL PRIMARY KEY,
            id_dispositivo INT NOT NULL,
            id_usuario INT NOT NULL,
            s3_key VARCHAR(500) NOT NULL UNIQUE,
            nombre_archivo_original VARCHAR(255) NOT NULL,
            formato_mime VARCHAR(60) NOT NULL,
            peso_bytes BIGINT NOT NULL,
            hash_sha256 VARCHAR(64),
            fecha_subida TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT ck_evidencia_asociacion CHECK (id_dispositivo > 0)
        );
        CREATE TABLE IF NOT EXISTS auditoria_eventos (
            id_evento SERIAL PRIMARY KEY,
            event_id VARCHAR(64) UNIQUE NOT NULL,
            event_type VARCHAR(60) NOT NULL,
            source_service VARCHAR(60) NOT NULL,
            codigo_qr VARCHAR(50),
            correlation_id VARCHAR(64),
            payload_json TEXT NOT NULL,
            delivery_mode VARCHAR(30) NOT NULL DEFAULT 'local',
            fecha_evento TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        cursor.executescript(ddl)
        cursor.execute("ALTER TABLE dispositivo ADD COLUMN IF NOT EXISTS activo INT DEFAULT 1")

    else:
        ddl = """
        CREATE TABLE IF NOT EXISTS rol_sistema (
            id_rol_sistema INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            nombre TEXT UNIQUE NOT NULL,
            descripcion TEXT
        );
        CREATE TABLE IF NOT EXISTS usuario (
            id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'ROL_OPERADOR',
            activo INTEGER DEFAULT 1,
            fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS categoria_dispositivo (
            id_categoria INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            nombre TEXT UNIQUE NOT NULL,
            descripcion TEXT
        );
        CREATE TABLE IF NOT EXISTS centro_acopio (
            id_centro INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_centro TEXT UNIQUE NOT NULL,
            nombre TEXT NOT NULL,
            direccion TEXT NOT NULL,
            capacidad_max_unidades INTEGER DEFAULT 1000,
            capacidad_max_kg REAL DEFAULT 5000.0,
            activo INTEGER DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS lote (
            id_lote INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_lote TEXT UNIQUE NOT NULL,
            id_generador INTEGER DEFAULT 1,
            cantidad_declarada INTEGER NOT NULL,
            peso_declarado_kg REAL,
            observaciones TEXT,
            fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS estado_dispositivo (
            id_estado INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            nombre TEXT NOT NULL,
            es_terminal INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS dispositivo (
            id_dispositivo INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_qr TEXT UNIQUE NOT NULL,
            numero_serie TEXT,
            id_modelo INTEGER DEFAULT 1,
            id_lote INTEGER,
            id_condicion INTEGER DEFAULT 1,
            peso_kg REAL NOT NULL,
            observaciones TEXT,
            id_centro_actual INTEGER DEFAULT 1,
            activo INTEGER DEFAULT 1,
            fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS historial_estado (
            id_historial INTEGER PRIMARY KEY AUTOINCREMENT,
            id_dispositivo INTEGER NOT NULL,
            numero_secuencia INTEGER NOT NULL,
            id_estado INTEGER NOT NULL,
            id_usuario INTEGER DEFAULT 1,
            fecha_inicio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            fecha_fin TIMESTAMP,
            observacion TEXT
        );
        CREATE TABLE IF NOT EXISTS evaluacion_tecnica (
            id_evaluacion INTEGER PRIMARY KEY AUTOINCREMENT,
            id_dispositivo INTEGER NOT NULL,
            id_clasificacion INTEGER NOT NULL,
            diagnostico_funcional TEXT,
            diagnostico_estetico TEXT,
            aprobado_reutilizacion INTEGER DEFAULT 0,
            fecha_evaluacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS destino_final (
            id_destino INTEGER PRIMARY KEY AUTOINCREMENT,
            id_dispositivo INTEGER NOT NULL,
            id_tipo_destino INTEGER NOT NULL,
            entidad_receptora TEXT NOT NULL,
            certificado_numero TEXT NOT NULL,
            fecha_entrega TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            observaciones TEXT
        );
        CREATE TABLE IF NOT EXISTS evidencia (
            id_evidencia INTEGER PRIMARY KEY AUTOINCREMENT,
            id_dispositivo INTEGER NOT NULL,
            id_usuario INTEGER NOT NULL,
            s3_key TEXT NOT NULL UNIQUE,
            nombre_archivo_original TEXT NOT NULL,
            formato_mime TEXT NOT NULL,
            peso_bytes INTEGER NOT NULL,
            hash_sha256 TEXT,
            fecha_subida TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            CHECK (id_dispositivo > 0)
        );
        CREATE TABLE IF NOT EXISTS auditoria_eventos (
            id_evento INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id TEXT UNIQUE NOT NULL,
            event_type TEXT NOT NULL,
            source_service TEXT NOT NULL,
            codigo_qr TEXT,
            correlation_id TEXT,
            payload_json TEXT NOT NULL,
            delivery_mode TEXT NOT NULL DEFAULT 'local',
            fecha_evento TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        cursor.executescript(ddl)
        cursor.execute("PRAGMA table_info(dispositivo)")
        if "activo" not in {row["name"] for row in cursor.fetchall()}:
            cursor.execute("ALTER TABLE dispositivo ADD COLUMN activo INTEGER DEFAULT 1")

    if load_settings().ENVIRONMENT.lower() != "production":
        _seed_initial_catalogs(cursor, conn)
