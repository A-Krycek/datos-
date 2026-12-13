from microservices.shared.database import get_connection, is_postgres
from . import v001_initial_schema, v002_referential_integrity, v003_network, v004_custody, v005_web


def migrate():
    conn = get_connection()
    try:
        cursor = conn.cursor()
        if is_postgres():
            cursor.execute("SELECT pg_advisory_xact_lock(740913)")
        cursor.execute("CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY)")
        for version, migration in enumerate((v001_initial_schema, v002_referential_integrity, v003_network, v004_custody, v005_web), 1):
            cursor.execute("SELECT version FROM schema_migrations WHERE version = ?", (version,))
            if cursor.fetchone() is None:
                migration.apply(conn)
                cursor.execute("INSERT INTO schema_migrations (version) VALUES (?)", (version,))
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    migrate()
    import os
    if os.getenv("PROVISION_RDS_ROLES") == "1":
        from .rds_roles import provision
        provision()
