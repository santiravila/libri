from app.main import app
from app.usuarios.dependencies import get_service_dependency as get_usuario_service
import pytest

pytestmark = pytest.mark.api


def test_sesiones_login_indistinguishable_error_response(crear_usuario, client, usuario_service):
    app.dependency_overrides[get_usuario_service] = lambda: usuario_service
    # im not overriding sesiones service because it never gets to be called in login

    crear_usuario(email="test@test.com", password="correct")
    inactive_user = crear_usuario(activo=False, password="pass")

    response_incorrect_password = client.post("/sesiones/login", json={"email": "test@test.com", "password": "incorrect"})
    status_code_incorrect_password = response_incorrect_password.status_code

    response_inactive_user = client.post("/sesiones/login", json={"email": inactive_user.email, "password": "pass"})
    status_code_inactive_user = response_inactive_user.status_code

    assert status_code_incorrect_password == 401
    assert status_code_inactive_user == 401
    assert response_incorrect_password.json() == response_inactive_user.json()
