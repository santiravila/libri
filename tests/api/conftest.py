import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.usuarios.dependencies import get_service_dependency as get_usuario_service
from app.sesiones.dependencies import usuario_actual
from tests.fakes import BrokenUserService


@pytest.fixture
def client():
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def login_as(client, usuario_service):
    app.dependency_overrides[get_usuario_service] = lambda: usuario_service

    def _login(usuario):
        app.dependency_overrides[usuario_actual] = lambda: usuario
        return usuario
    
    return _login
