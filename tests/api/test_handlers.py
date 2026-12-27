import pytest
from app.main import app
from app.usuarios.dependencies import get_service_dependency as get_usuario_service
from app.core.exceptions import EmailYaRegistrado
from fastapi.testclient import TestClient
from tests.fakes import BrokenUserService

pytestmark = pytest.mark.api



@pytest.fixture
def client_500():
    app.dependency_overrides[get_usuario_service] = lambda: BrokenUserService()
    yield TestClient(app, raise_server_exceptions=False)
    app.dependency_overrides.clear()


def test_handler_crear_usuario_duplicate_email_409(client, crear_usuario, usuario_service):
    crear_usuario(email="existing@test.com")
    app.dependency_overrides[get_usuario_service] = lambda: usuario_service

    response = client.post("/usuarios", json={"nombre":"test", "email":"existing@test.com", "password":"secret"})

    assert response.status_code == 409
    assert response.json()["detail"] == EmailYaRegistrado().mensaje


# for the 500 server error, swap out a piece a route depends on to force it to fail
def test_catch_all_handler_500(client_500):
    response = client_500.post("/usuarios", json={"nombre": "testname", "email":"test@mail.com", "password": "secret"})

    assert response.status_code == 500
    assert "secret-internal-detail" not in response.text
    assert response.json()["detail"]
