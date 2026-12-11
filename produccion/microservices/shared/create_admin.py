"""Provision a named administrator interactively in the configured database."""
import argparse
from getpass import getpass

from microservices.shared.database import get_connection
from microservices.shared.security import get_password_hash


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("username")
    username = parser.parse_args().username.strip()
    password = getpass("Contraseña nueva: ")
    if not username or len(username) > 50 or len(password) < 12 or len(password.encode()) > 72:
        parser.error("Usuario de 1 a 50 caracteres y contraseña de 12 caracteres a 72 bytes")
    if getpass("Confirmar contraseña: ") != password:
        parser.error("Las contraseñas deben coincidir")
    conn = get_connection()
    try:
        conn.cursor().execute("INSERT INTO usuario (username, password_hash, role) VALUES (?, ?, ?)",
                              (username, get_password_hash(password), "ROL_ADMIN"))
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    main()
