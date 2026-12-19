import os
# Must run before anything imports app.*. Settings() reads the env once, at import time
os.environ["DATABASE_URL"] = "postgresql+psycopg://fallback:fallback@localhost:0/fallbackdb"


import pytest
from tests.fakes import FakeHasher, UsuarioFakeRepo, FakeSession
from app.usuarios.service import UsuarioServicio
from app.usuarios.models import Usuario


@pytest.fixture
def hasher():
    return FakeHasher()

@pytest.fixture
def usuario_repo():
    return UsuarioFakeRepo()

@pytest.fixture
def session():
    return FakeSession()

@pytest.fixture
def usuario_service(usuario_repo, session, hasher):
    return UsuarioServicio(repo=usuario_repo, session=session, hasher=hasher)

@pytest.fixture
def crear_usuario(usuario_repo, hasher):
    def _crear(nombre: str = "santi", email: str = "santi@test.com", password: str = "pass", activo=True):
        password_hash = hasher.hash(password)
        user = Usuario(
            nombre=nombre,
            email=email,
            password_hash=password_hash,
            activo=activo
        )
        saved_user = usuario_repo.guardar_usuario(user)
        return saved_user
    return _crear