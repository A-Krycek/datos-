"""Crea usuarios de demostracion exclusivamente en desarrollo.

Uso: python -m backend.scripts.seed_dev --password '<password>'
"""

import argparse
import os

from backend.app.database import get_connection, init_db
from backend.app.security import get_password_hash


USERS = (
    ("admin_sys", "ROL_ADMIN", 1),
    ("operador_carlos", "ROL_OPERADOR", 2),
    ("tecnico_maria", "ROL_TECNICO", 3),
    ("logistica_diego", "ROL_LOGISTICA", 4),
    ("auditor_ana", "ROL_AUDITOR", 5),
)


def main() -> None:
    if os.getenv("ENVIRONMENT", "development").lower() == "production":
        raise SystemExit("seed_dev.py esta prohibido en produccion")

    parser = argparse.ArgumentParser(description="Seed de usuarios locales EcoRAEE")
    parser.add_argument("--password", required=True, help="Password temporal para los usuarios demo")
    args = parser.parse_args()

    init_db()
    db = get_connection()
    try:
        cursor = db.cursor()
        for username, role, user_id in USERS:
            cursor.execute(
                """INSERT INTO usuario (id_usuario, username, password_hash, role, activo)
                   VALUES (?, ?, ?, ?, 1)
                   ON CONFLICT(username) DO UPDATE SET password_hash = excluded.password_hash,
                       role = excluded.role, activo = 1""",
                (user_id, username, get_password_hash(args.password), role),
            )
        db.commit()
    finally:
        db.close()
    print(f"Seed de desarrollo completado: {len(USERS)} usuarios")


if __name__ == "__main__":
    main()
