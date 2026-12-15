import pytest
from tests.fakes import FakeHasher, UsuarioFakeRepo, FakeSession
from app.usuarios.service import UsuarioServicio
from app.usuarios.models import Usuario


@pytest.fixture
def hasher():
    return FakeHasher()

@pytest.fixture
def repo():
    return UsuarioFakeRepo()

@pytest.fixture
def session():
    return FakeSession()

@pytest.fixture
def service(repo, session, hasher):
    return UsuarioServicio(repo=repo, session=session, hasher=hasher)

@pytest.fixture
def crear_usuario(repo, hasher):
    def _crear(nombre: str = "santi", email: str = "santi@test.com", password: str = "pass", activo=True):
        password_hash = hasher.hash(password)
        user = Usuario(
            nombre=nombre,
            email=email,
            password_hash=password_hash,
            activo=activo
        )
        saved_user = repo.guardar_usuario(user)
        return saved_user
    return _crear
