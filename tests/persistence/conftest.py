from app.usuarios.models import Rol, Usuario
from app.libros.models import Libro, Genero, Tipo
from app.bitacoras.models import Bitacora, Estado
import pytest
from app.core.config import settings
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
import uuid
import subprocess
import sys
import os
from pathlib import Path


def _run_alembic(args: list[str], db_url: str, project_root: Path) -> None:
    env = os.environ.copy()
    env["MIGRATION_DATABASE_URL"] = db_url
    env["DATABASE_URL"] = db_url

    try:
        subprocess.run(
            [sys.executable, "-m", "alembic", *args], # command to execute in subprocess
            env=env, # inherited env variables
            cwd=project_root,
            check=True, # fail loudly
            capture_output=True,
            text=True
        )
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(
            f"Alembic {' '.join(args)} failed:\n{exc.stderr or exc.stdout}"
        ) from exc


@pytest.fixture(scope="session")
def test_engine():
    test_db_url = settings.TEST_DATABASE_URL
    if test_db_url is not None:
        db_name = test_db_url.rsplit("/", 1)[-1]

    if os.getenv("CI") == "true":
        if test_db_url is None:
            pytest.fail(reason="Unable to get test db url")              
        elif not db_name.endswith("_test"):
            pytest.fail(reason="TEST_DATABASE_URL is not set; skipping persistence tests")
    else:
        if test_db_url is None:
            pytest.skip(reason="Unable to get test db url")
        elif not db_name.endswith("_test"):
            pytest.skip(reason="TEST_DATABASE_URL is not set; skipping persistence tests")


    engine = create_engine(url=test_db_url)
    with engine.begin() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))

    project_root = Path(__file__).parent.parent.parent
    _run_alembic(args=["upgrade", "head"], db_url=test_db_url, project_root=project_root)
    _run_alembic(args=["check"], db_url=test_db_url, project_root=project_root)

    yield engine

    engine.dispose()


@pytest.fixture
def db_session(test_engine):
    """
    cleanup relies on nothing commiting. If a test ever goes through a service (which commits)
    this fixture needs an outer transaction
    """
    with Session(test_engine) as session:
        yield session


@pytest.fixture
def user_create(db_session):
    def _user(nombre="test", password_hash="testpass", rol=Rol.LECTOR, activo=True,  email: str | None = None):
        if email is None:
            email = uuid.uuid4().hex[:8]+"unique@gmail.com"
        user = Usuario(
            nombre=nombre,
            email=email,
            password_hash=password_hash,
            rol=rol,
            activo=activo
        )
        db_session.add(user)
        db_session.flush()
        db_session.refresh(user)
        return user
    return _user


@pytest.fixture
def book_create(db_session, user_create):
    def _book(titulo="test", genero=Genero.CLASICO, tipo=Tipo.PRIVADO, activo=True, num_paginas=100, id_creador: int | None = None, isbn: str | None = None):
        if isbn is None:
            isbn = uuid.uuid4().hex[:8]+"valid_isbn"
        if id_creador is None:
            id_creador = user_create().id
        book = Libro(
            titulo=titulo,
            genero=genero,
            tipo=tipo,
            activo=activo,
            num_paginas=num_paginas,
            id_creador=id_creador,
            isbn=isbn
        )
        db_session.add(book)
        db_session.flush()
        db_session.refresh(book)
        return book
    return _book


@pytest.fixture
def bitacora_create(db_session, user_create, book_create):
    def _bitacora(estado=Estado.QUIERO_LEER, eliminado_en=None, calificacion=None, id_usuario: int | None = None, id_libro: int | None = None):
        if id_usuario is None:
            id_usuario = user_create().id
        if id_libro is None:
            id_libro = book_create(id_creador=id_usuario).id
        bitacora = Bitacora(
            estado=estado,
            eliminado_en=eliminado_en,
            calificacion=calificacion,
            id_usuario=id_usuario,
            id_libro=id_libro
        )
        db_session.add(bitacora)
        db_session.flush()
        db_session.refresh(bitacora)
        return bitacora
    return _bitacora