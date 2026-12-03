"""Promueve un usuario a admin por email.

Uso:
    python -m app.scripts.promote_admin <email>
"""
from ..infra.database import engine
from sqlalchemy import text
import sys


def promote_user(email: str) -> int:
    with engine.begin() as conn:
        resultado = conn.execute(
            text("UPDATE usuarios SET rol = 'admin' WHERE email = :email"),
            {"email": email},
        )
        return resultado.rowcount


def main(email: str) -> None:
    filas = promote_user(email)
    if filas == 0:
        print(f"No se encontro ningun usuario con email '{email}'.")
        sys.exit(1)
    print(f"Usuario '{email}' promovido a admin.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python -m app.scripts.promote_admin <email>")
        sys.exit(1)
    main(sys.argv[1])
