from microservices.shared.config import load_settings
import sqlite3
from pathlib import Path
from urllib.parse import unquote


DEFAULT_DB_URL = "sqlite:///./ecoraee_dev.db"


def get_database_url() -> str:
    return load_settings().DATABASE_URL


def is_postgres() -> bool:
    url = get_database_url()
    return url.startswith("postgresql://") or url.startswith("postgres://")


def sqlite_path_from_url(db_url: str) -> Path:
    """Resuelve la ruta SQLite desde DATABASE_URL para soportar bases temporales en pruebas."""
    raw_path = unquote(db_url.removeprefix("sqlite:///"))
    path = Path(raw_path)
    if raw_path.startswith("./") or not path.is_absolute():
        return Path(__file__).resolve().parent.parent.parent / raw_path.lstrip("./")
    return path


class AdaptableCursor:
    """Cursor que adapta consultas SQL estándar entre SQLite (?) y PostgreSQL (%s)."""

    def __init__(self, raw_cursor, is_pg: bool = False):
        self._c = raw_cursor
        self._is_pg = is_pg

    def execute(self, query: str, params=()):
        if self._is_pg:
            query = query.replace("?", "%s").replace("datetime('now')", "NOW()").replace('datetime("now")', "NOW()")
        if params:
            self._c.execute(query, tuple(params))
        else:
            self._c.execute(query)
        return self

    def executescript(self, script: str):
        if self._is_pg:
            self._c.execute(script)
        else:
            self._c.executescript(script)
        return self

    def fetchone(self):
        return self._c.fetchone()

    def fetchall(self):
        return self._c.fetchall()

    @property
    def lastrowid(self):
        return getattr(self._c, "lastrowid", None)


class AdaptableConnection:
    """Conexión envoltorio para unificar operaciones de SQLite y PostgreSQL."""

    def __init__(self, raw_conn, is_pg: bool = False):
        self._conn = raw_conn
        self._is_pg = is_pg

    def cursor(self) -> AdaptableCursor:
        return AdaptableCursor(self._conn.cursor(), self._is_pg)

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()


def get_connection() -> AdaptableConnection:
    """Retorna una conexión activa a PostgreSQL (RDS) o SQLite nativo."""
    db_url = get_database_url()
    if db_url.startswith("postgresql://") or db_url.startswith("postgres://"):
        import psycopg2
        from psycopg2.extras import RealDictCursor

        import os

        options = {}
        if os.getenv("PG_USE_IAM") == "1":
            import boto3

            options["password"] = boto3.client("rds", region_name=os.environ["AWS_REGION"]).generate_db_auth_token(
                DBHostname=os.environ["PGHOST"], Port=5432, DBUsername=os.environ["PGUSER"]
            )
        raw = psycopg2.connect(db_url, cursor_factory=RealDictCursor, **options)
        return AdaptableConnection(raw, is_pg=True)

    db_path = sqlite_path_from_url(db_url)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    raw = sqlite3.connect(str(db_path), check_same_thread=False)
    raw.row_factory = sqlite3.Row
    raw.execute("PRAGMA foreign_keys = ON")
    return AdaptableConnection(raw, is_pg=False)


def get_db():
    """Generador de conexión para inyección de dependencias en FastAPI."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def check_db_health() -> bool:
    """Ejecuta una consulta mínima para verificar disponibilidad de RDS/SQLite."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1 AS ok")
        cursor.fetchone()
        return True
    except Exception:
        return False
    finally:
        if conn is not None:
            conn.close()


def init_db() -> None:
    from microservices.shared.migrations.__main__ import migrate

    migrate()
